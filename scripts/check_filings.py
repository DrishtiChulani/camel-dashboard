#!/usr/bin/env python3
"""Check SEC EDGAR for newer 10-Q/10-K filings than the dashboard covers.

Writes refresh_status.json, which the site reads to show when it was last
checked and whether a newer quarter has been filed. It never edits financial
figures: several ratios on the dashboard (CET1, LCR, charge-offs, averages)
are not consistently tagged in SEC XBRL, so those need a person to read the
filing. This job exists so that gap is noticed automatically instead of
silently going stale.
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "CAMEL peer dashboard automated filing check (research project)"}
BANKS = {"JPM": "0000019617", "BAC": "0000070858"}
FORMS = ("10-Q", "10-K")
TIMEOUT = 30


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.load(r)


def latest_filing(cik):
    """Most recent 10-Q or 10-K for a filer, by period end."""
    data = fetch_json(f"https://data.sec.gov/submissions/CIK{cik}.json")
    recent = data["filings"]["recent"]
    best = None
    for form, filed, period, acc in zip(
        recent["form"], recent["filingDate"], recent["reportDate"], recent["accessionNumber"]
    ):
        if form not in FORMS or not period:
            continue
        if best is None or period > best["period"]:
            best = {
                "form": form,
                "period": period,
                "filed": filed,
                "accession": acc,
                "url": (
                    f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/"
                    f"{acc.replace('-', '')}/{acc}-index.htm"
                ),
            }
    return best


def quarter_end(label):
    """'2026 Q3' -> '2026-09-30'."""
    m = re.match(r"(\d{4})\s*Q([1-4])", label.strip())
    if not m:
        return None
    year, q = int(m.group(1)), int(m.group(2))
    return f"{year}-{ {1: '03-31', 2: '06-30', 3: '09-30', 4: '12-31'}[q] }"


def dashboard_through():
    html = (ROOT / "index.html").read_text(encoding="utf-8", errors="replace")
    # The page stores an en dash as a JSON escape; normalise before parsing.
    for esc in ("\\u2013", "\\u2014"):
        html = html.replace(esc, "-")
    m = re.search(r'"period":\s*"([^"]+)"', html)
    if not m:
        raise SystemExit("Could not read the coverage period from index.html")
    period = m.group(1)
    last = re.split(r"[–-]", period)[-1].strip()
    return last, quarter_end(last)


def main():
    through_label, through_end = dashboard_through()
    banks, problems = {}, []
    for name, cik in BANKS.items():
        try:
            banks[name] = latest_filing(cik)
        except Exception as exc:  # network or schema change
            problems.append(f"{name}: {exc}")
            banks[name] = None

    periods = [b["period"] for b in banks.values() if b]
    common = min(periods) if len(periods) == len(BANKS) else None
    newer = bool(common and through_end and common > through_end)

    status = {
        "checkedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dashboardThrough": through_label,
        "latestCommonPeriod": common,
        "status": "error" if problems else ("update_available" if newer else "current"),
        "banks": banks,
    }
    if problems:
        status["message"] = "Filing check could not complete: " + "; ".join(problems)
    elif newer:
        status["message"] = (
            f"Newer filings are available for the period ending {common}. "
            f"The dashboard still reflects {through_label}."
        )
    else:
        status["message"] = (
            f"Checked SEC EDGAR: no newer 10-Q or 10-K than {through_label} for both banks."
        )

    (ROOT / "refresh_status.json").write_text(
        json.dumps(status, indent=2) + "\n", encoding="utf-8"
    )
    print(status["message"])

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(f"## Filing check\n\n{status['message']}\n\n")
            for name, b in banks.items():
                if b:
                    fh.write(f"- **{name}** {b['form']} for {b['period']}, filed {b['filed']}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())




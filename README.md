# CAMEL peer dashboard — JPMorgan Chase vs. Bank of America

A single-page research dashboard that compares the two banks across capital, asset
quality, management, earnings and liquidity, using figures taken from SEC filings
and company earnings releases.

**Live site:** https://drishtichulani.github.io/camel-dashboard/

## What it does

- Compares the banks quarter by quarter from 2019 Q1 to 2026 Q3, with each figure
  tied to the filing it came from.
- Separates disclosed one-off items out of reported earnings so the two banks can be
  compared on a cleaner basis, and shows how much of the gap each item explains.
- Lets you change a driver (deposit beta, asset-yield pass-through, provision rate)
  and see which line of the forecast moves most. Scenarios are illustrative and not
  backtested.
- Flags material quarter-on-quarter changes above thresholds you set, and lists dated
  news and events with sources.
- Downloads three CSVs: quarterly comparison, ratio provenance, and days with
  missing data.

It is public-data research, not a supervisory CAMELS rating, and it does not declare
one bank "better" than the other. Where the banks diverge, the dashboard explains what
the ratio measures and how to read the gap.

## Automated data check

`scripts/check_filings.py` queries SEC EDGAR for the most recent 10-Q and 10-K from
both banks and writes `refresh_status.json`. A scheduled GitHub Action
(`.github/workflows/refresh.yml`) runs it every Monday and commits the result, so the
site can show when it was last checked and whether a newer quarter has been filed.

The check deliberately does not rewrite financial figures. Several measures on the
dashboard — CET1 ratios, LCR, net charge-offs, average balances, held-to-maturity
securities — are not consistently tagged in SEC XBRL data, so those need a person to
read the filing. The automation exists so that a stale dashboard gets noticed instead
of quietly going out of date.

## Research basis

The site includes a short section naming the studies that shaped how it is built,
each with what it contributes: what public data can show, why peer comparison helps,
and which disclosures deserve a second look.

- Cole & Gunther, "A CAMEL Rating's Shelf Life," Federal Reserve Bank of Dallas, 1995
- Flannery, "Using Market Information in Prudential Bank Supervision," *Journal of
  Money, Credit and Banking*, 1998
- De Franco, Kothari & Verdi, "The Benefits of Financial Statement Comparability,"
  *Journal of Accounting Research*, 2011
- Bushman & Williams, "Accounting Discretion, Loan Loss Provisioning, and Discipline
  of Banks' Risk-Taking," *Journal of Accounting and Economics*, 2012
- Drechsler, Savov & Schnabl, "The Deposits Channel of Monetary Policy," *Quarterly
  Journal of Economics*, 2017
- Blankespoor, de Haan & Marinovic, "Disclosure Processing Costs, Investors'
  Information Choice, and Equity Market Outcomes," *Journal of Accounting and
  Economics*, 2020

## Run locally

```bash
python3 -m http.server 8099
# then open http://127.0.0.1:8099/index.html
```

To run the filing check on its own:

```bash
python3 scripts/check_filings.py
```

## Sources

Figures are drawn from JPMorgan Chase and Bank of America 10-Q and 10-K filings, their
quarterly earnings releases and supplements, and Federal Reserve regulatory releases.
Each news item and each ratio on the site links to its source.

### Draft copy! Will need to be validated!

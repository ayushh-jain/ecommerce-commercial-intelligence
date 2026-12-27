# E-commerce Commercial Intelligence

**Portfolio case study · commercial analytics · Python, SQL, customer segmentation and Power BI**

[Power BI report](RetailPerformance.pbit) · [SQL reporting views](report.sql) · [Model guide](BI_model.md)

## Business question
Which reporting periods and markets drive net transaction value, and which identified customers could warrant retention-focused investigation?

This case study uses publicly available transaction records from a UK online retailer. The analysis describes historical performance and makes no claim of commercial uplift.

![Sales trends and customer segments](overview.png)

## Findings

| Metric | Result |
|---|---:|
| Source invoice lines | 541,909 |
| Retained priced, nonzero-quantity lines | 539,392 |
| Gross positive-line value | £10.67m |
| Negative-line value | £0.897m |
| Net transaction value | £9.77m |
| Sales invoices counted per month/country | 19,960 |
| Identified buying customers | 4,338 |

November 2011 recorded the highest full-month net value (£1.462m), compared with £1.071m in October. December 2011 contains only nine days and should not be compared as a complete trading month. Negative-line value is 8.4% of gross positive value across this snapshot; this is neither a product return rate nor gross margin.

The recent-repeat segment (purchased within 90 days, at least three sales invoices) includes 1,725 customers; 285 lapsed repeat customers are a candidate group for a measured reactivation experiment. These are rules-based descriptive segments, not ML predictions, and profitability is unknown.

## Power BI report

Download [RetailPerformance.pbit](RetailPerformance.pbit) using **Download raw file** and open it in Power BI Desktop on Windows. Load the report, then save a local copy as a PBIX. The template includes the query definitions and a snapshot of the SQL results. No database credentials are needed.

- **Trading** shows net transaction value, gross sales, invoice count and negative-line value. Select a market and period. Use *Complete months* to exclude December 2011.
- **Customer segments** shows buyer counts and spend for four groups. Choose *Lapsed* and *Repeat* to inspect the 285 buyers who could be considered for a reactivation pilot.

## Running the analysis

- [BI model and DAX measures](BI_model.md), [SQL](queries.sql), [country-month fact](country_month.csv), [segment summary](customer_segments.csv), [data audit and hash](source_manifest.json).
- Python 3.12; the rebuild fetches the source archive (22.6 MB) or takes --raw-dir containing retail.zip.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python analysis.py
python -m unittest -v
sqlite3 analytics.sqlite < queries.sql
```

[build_report.py](build_report.py) loads the analytical CSVs into SQLite, runs [report.sql](report.sql) and packages the results in Power Query. Desktop refresh reloads this snapshot. To update the report after changing the analysis, install [pbi-tools Core 1.2.0](https://pbi.tools/) and run `python build_report.py` with `pbi-tools.core` on PATH or specify its path with `--compiler`.

`python build_report.py --check` compares the template data with the SQL views and checks the page order, layout bounds and visual field references. These checks run without Power BI Desktop. Rendering and DAX results still need verification in Desktop.

## Analytical design

Grain = one original invoice line, then month × country. Positive-quantity, positive-price lines contribute gross value; negative-quantity positive-price lines reduce it. Exclude 2,517 nonpositive-price, zero-quantity or invalid cancellation-sign rows. Retain 5,268 exact duplicate-looking rows because no stable line ID exists to prove duplication. Report missing CustomerID (135,080 raw lines) rather than fabricate IDs; still include eligible anonymous sales in totals. Confirm each invoice has only one country. Gross invoice value = gross value / unique positive invoices in selected month-country grain; exclude negative invoices from the denominator.

Customer segments use identified positive-quantity sales only: reference date 2011-12-10, recent ≤90 days, repeat ≥3 distinct sales invoices. Gross value is not customer net value; the snapshot does not track journeys over time. Aggregated segments contain no customer IDs.

## Source and limitations
Chen, D. (2015), [Online Retail](https://archive.ics.uci.edu/dataset/352/online%2Bretail), UCI Machine Learning Repository, DOI [10.24432/C5BW33](https://doi.org/10.24432/C5BW33), CC BY 4.0. Observations 1 December 2010–9 December 2011; accessed 22 December 2026. This repository includes derived aggregates only. Historic data, no cost/marketing attribution or linked return references; financial values are transaction-line proxies, not audited revenue. The missing-ID population limits customer insights. No causal inference.

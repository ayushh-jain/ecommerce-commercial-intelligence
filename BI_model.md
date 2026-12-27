# Retail performance in Power BI

[RetailPerformance.pbit](RetailPerformance.pbit) imports two independent result sets from [report.sql](report.sql). The sales table has 314 market-month observations. The customer table has four rows covering identified buyers at 10 December 2011. Linking the two on an artificial key would give the impression that a customer's segment was observed in each month. Each page therefore has its own slicers.

## Trading

The gross and negative-line measures sum values across the active market and time selection. The ratio measures use those totals. Market share retains the period and coverage selections when removing the market filter.

```dax
Net = [Gross] - [Negative lines]
Gross per invoice = DIVIDE([Gross], [Sales invoices])
Negative share = DIVIDE([Negative lines], [Gross])
Market share = DIVIDE([Net], CALCULATE([Net], REMOVEFILTERS('Sales'[Market])))
```

With all filters cleared, check 19,960 sales invoices and £9,769,872.05 net transaction value. For November 2011 the expected net amount is £1,461,756.25. December 2011 covers only nine days.

## Customer segments

Count buyers and orders within the selection. Recalculate gross per buyer from the sums. Customer share always uses 4,338 identified purchasers as the denominator in this release. Median days is displayed at segment level because a median of group medians would be misleading.

| Selection | Customers | Orders |
|---|---:|---:|
| Recent repeat | 1,725 | 14,162 |
| Recent occasional | 1,164 | 1,682 |
| Lapsed repeat | 285 | 1,207 |
| Lapsed occasional | 1,164 | 1,481 |

These are reference values for checking the report in Power BI Desktop. The SQL results are embedded in the template and contain aggregated measures only.

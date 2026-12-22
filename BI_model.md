# Commercial BI specification
FactCountryMonth: country × month, with additive gross and negative transaction values and invoice counts (invoice-to-country uniqueness validated). DimMonth and DimCountry filter fact; CustomerSegment is a disconnected snapshot at the end of the observation period, not a historical cohort.

```dax
Gross Sales = SUM(FactCountryMonth[gross_gbp])
Negative Value = SUM(FactCountryMonth[returns_gbp])
Net Sales = [Gross Sales] - [Negative Value]
Orders = SUM(FactCountryMonth[sales_orders])
Gross Invoice Value = DIVIDE([Gross Sales], [Orders])
Negative Value % = DIVIDE([Negative Value], [Gross Sales])
```

Stakeholder: trading manager wants monthly performance, market mix and customer repeat behaviour. Acceptance: country/month filters recalculate additive numerators; partial Dec 2011 excluded from month-on-month comparison; customer snapshot not multiplied by month; no profit or true return rates inferred from absence of cost and linked original invoices. This is a BI-ready specification, not a .pbix deliverable.

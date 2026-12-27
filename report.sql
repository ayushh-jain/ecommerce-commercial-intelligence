-- Positive and negative values are additive. Recalculate ratios in filter context.
CREATE VIEW Sales AS
SELECT month AS Period, country AS Market, gross_gbp AS PositiveValue,
       returns_gbp AS NegativeValue, sales_orders AS InvoiceCount,
       CASE WHEN month='2011-12' THEN 'Partial month' ELSE 'Complete months' END AS Coverage
FROM country_month ORDER BY month, country;

-- This snapshot has no market or month attribution. Keep it independent.
CREATE VIEW Customers AS
SELECT segment AS Segment, customers AS Buyers, orders AS Invoices,
       gross_gbp AS Spend, median_recency_days AS Days,
       CASE WHEN segment LIKE 'Recent%' THEN 'Recent' ELSE 'Lapsed' END AS Recency,
       CASE WHEN segment LIKE '%repeat' THEN 'Repeat' ELSE 'Occasional' END AS Frequency
FROM customer_segments ORDER BY segment;

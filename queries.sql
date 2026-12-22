-- SQLite; generated tables after python analysis.py
SELECT month,ROUND(SUM(net_gbp),2) AS net_gbp,SUM(sales_orders) AS orders,
 ROUND(SUM(gross_gbp)/NULLIF(SUM(sales_orders),0),2) AS gross_invoice_value
 FROM country_month GROUP BY month ORDER BY month;
WITH by_country AS (SELECT country,SUM(net_gbp) AS net FROM country_month GROUP BY country)
SELECT country,ROUND(net,2) AS net_gbp,ROUND(100.0*net/SUM(net) OVER(),2) AS share_pct
 FROM by_country ORDER BY net DESC;
WITH monthly AS (SELECT month,SUM(net_gbp) AS net FROM country_month WHERE month<>'2011-12' GROUP BY month),
 changes AS (SELECT *,LAG(net) OVER(ORDER BY month) AS previous FROM monthly)
SELECT month,ROUND(net,2) AS net_gbp,ROUND(100*(net-previous)/NULLIF(previous,0),2) AS mom_pct FROM changes;
SELECT segment,customers,orders,ROUND(gross_gbp,2) AS gross_gbp FROM customer_segments ORDER BY customers DESC;

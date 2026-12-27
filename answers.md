# Answer table

## Q1 Delivered orders after cleaning

```
 delivered_orders
           316981
```

```sql
SELECT count(*) AS delivered_orders FROM orders;
```

## Q2 Net GMV by city since launch

```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```

```sql
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
```

## Q3 Night share of orders since launch (%)

```
 night_share_pct
           16.89
```

```sql
SELECT round(100.0*avg((period='night')::INT),2) AS night_share_pct FROM orders WHERE since_launch;
```

## Q4 Average order value since launch

```
period    aov
   day 575.30
 night 475.08
```

```sql
SELECT period, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
```

## Q5 On-time % since launch

```
period  on_time_pct
   day        66.58
 night        80.31
```

```sql
SELECT period, round(100*avg(on_time),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
```

## Q6 Contribution margin per order since launch

```
period  cm_per_order
   day         97.17
 night        -21.52
```

```sql
WITH o AS (SELECT period, count(*) n, sum(net_revenue-rider_cost-packaging) cm FROM orders WHERE since_launch GROUP BY 1)
SELECT period, round((cm - CASE WHEN period='night' THEN (SELECT sum(store_cost) FROM store_nights) ELSE 0 END)/n,2) AS cm_per_order FROM o ORDER BY 1;
```

## Q7 Night contribution margin per order by city (most negative first)

```
     city  night_cm_per_order
Hyderabad              -52.14
 Gurugram              -50.65
   Mumbai               -9.41
Bengaluru               -1.77
```

```sql
WITH o AS (SELECT city, count(*) n, sum(net_revenue-rider_cost-packaging) cm FROM orders WHERE since_launch AND period='night' GROUP BY 1),
s AS (SELECT city, sum(store_cost) cost FROM store_nights GROUP BY 1)
SELECT city, round((cm-cost)/n,2) AS night_cm_per_order FROM o JOIN s USING (city) ORDER BY 2;
```

## Q8 Night repeat rate (%)

```
 night_customers  repeat_rate_pct
            8968            85.72
```

```sql
WITH c AS (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND period='night' GROUP BY 1)
SELECT count(*) AS night_customers, round(100.0*avg((n>=2)::INT),2) AS repeat_rate_pct FROM c;
```

## Q9 Refund rate since launch (%)

```
period  refund_rate_pct
   day             1.81
 night             2.72
```

```sql
SELECT period, round(100*sum(refund)/sum(gmv),2) AS refund_rate_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
```

## Q10 Duplicate rows removed

```
 duplicate_rows
           3702
```

```sql
SELECT (SELECT count(*) FROM raw) - (SELECT count(*) FROM dedup) AS duplicate_rows;
```

## Q11 Raw rows stamped in UTC

```
 utc_rows
   102224
```

```sql
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
```

## Q12 Night orders per assigned user since launch, and lift

```
 free_delivery  control  lift_pct
        0.7467   0.6501     14.85
```

```sql
WITH n AS (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND period='night' GROUP BY 1),
g AS (SELECT experiment_group, avg(coalesce(n,0)) per_user FROM assignment LEFT JOIN n USING (customer_id) GROUP BY 1)
SELECT round(max(per_user) FILTER (experiment_group='free_delivery'),4) AS free_delivery,
  round(max(per_user) FILTER (experiment_group='control'),4) AS control,
  round(100*(max(per_user) FILTER (experiment_group='free_delivery')/max(per_user) FILTER (experiment_group='control')-1),2) AS lift_pct FROM g;
```
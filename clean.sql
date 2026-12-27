-- Cleaning: parse time (legacy_pos is UTC, shift to IST) -> dedupe on order_id -> drop test orders -> fix city
CREATE OR REPLACE TABLE raw AS SELECT * FROM read_csv('data/orders.csv', types={'created_at':'VARCHAR'});
CREATE OR REPLACE TABLE dedup AS
SELECT * EXCLUDE (created_at, city),
  CASE WHEN created_at LIKE '%Z' THEN CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP) + INTERVAL '330 minutes'
       ELSE CAST(created_at AS TIMESTAMP) END AS ts,
  CASE lower(trim(city)) WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
    WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai' WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
    WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad' END AS city
FROM raw QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY source_system) = 1;
CREATE OR REPLACE TABLE rider AS SELECT * FROM read_csv('data/cost_rider_by_hour.csv');
CREATE OR REPLACE TABLE orders AS
WITH refunds AS (SELECT replace(order_id,'-R','') AS order_id, -sum(gmv) AS refund FROM dedup WHERE status='REFUNDED' AND NOT is_test GROUP BY 1)
SELECT d.order_id, d.customer_id, d.store_id, d.city, d.ts, d.gmv, d.discount, d.delivery_fee,
  coalesce(r.refund,0) AS refund,
  CASE WHEN hour(d.ts) < 4 THEN 'night' ELSE 'day' END AS period,
  d.ts >= TIMESTAMP '2026-09-28' AS since_launch,
  (d.delivered_minutes <= d.promised_minutes)::INT AS on_time,
  (0.22*(d.gmv-d.discount) + d.delivery_fee)::DOUBLE AS net_revenue,
  c.rider_cost_per_order AS rider_cost, 7.0::DOUBLE AS packaging
FROM dedup d JOIN rider c ON c.hour = hour(d.ts) LEFT JOIN refunds r USING (order_id)
WHERE d.status='DELIVERED' AND NOT d.is_test;
-- one row per night-enabled store per night since launch, including nights with zero orders
CREATE OR REPLACE TABLE store_nights AS
SELECT s.store_id, s.city, n.night::DATE AS night, 2300::DOUBLE AS store_cost
FROM read_csv('data/stores.csv') s,
  generate_series(TIMESTAMP '2026-09-28', (SELECT max(ts)::DATE::TIMESTAMP FROM orders), INTERVAL 1 DAY) n(night)
WHERE s.night_enabled;
CREATE OR REPLACE TABLE assignment AS SELECT * FROM read_csv('data/experiment_assignment.csv');

-- Zippto Night Owl SQL
-- Dialect: PostgreSQL-style SQL. Table names assumed:
-- orders, customers, stores, experiment_assignment, cost_rider_by_hour
-- Definitions: night = 00:00 to 04:00 IST, since launch = 2026-09-28 00:00 IST.

WITH raw_counts AS (
    SELECT
        COUNT(*) AS raw_rows,
        COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_rows,
        SUM(CASE WHEN source_system = 'legacy_pos' THEN 1 ELSE 0 END) AS utc_rows
    FROM orders
),
orders_ist AS (
    SELECT
        *,
        CASE
            WHEN source_system = 'legacy_pos'
                THEN (created_at::timestamp AT TIME ZONE 'UTC' AT TIME ZONE 'Asia/Kolkata')
            ELSE created_at::timestamp
        END AS ts_ist,
        CASE LOWER(TRIM(city))
            WHEN 'bengaluru' THEN 'Bengaluru'
            WHEN 'bangalore' THEN 'Bengaluru'
            WHEN 'blr' THEN 'Bengaluru'
            WHEN 'mumbai' THEN 'Mumbai'
            WHEN 'bombay' THEN 'Mumbai'
            WHEN 'gurugram' THEN 'Gurugram'
            WHEN 'gurgaon' THEN 'Gurugram'
            WHEN 'hyderabad' THEN 'Hyderabad'
            WHEN 'hyd' THEN 'Hyderabad'
        END AS city_clean,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY created_at) AS rn
    FROM orders
),
clean AS (
    SELECT *
    FROM orders_ist
    WHERE rn = 1
      AND LOWER(is_test::text) <> 'true'
),
refunds AS (
    SELECT
        REPLACE(order_id, '-R', '') AS base_id,
        SUM(gmv) AS refund_gmv_negative
    FROM clean
    WHERE status = 'REFUNDED'
    GROUP BY REPLACE(order_id, '-R', '')
),
delivered AS (
    SELECT
        c.*,
        COALESCE(-r.refund_gmv_negative, 0) AS refund_gmv,
        c.gmv - COALESCE(-r.refund_gmv_negative, 0) AS net_gmv,
        EXTRACT(HOUR FROM c.ts_ist)::int AS hour_ist,
        EXTRACT(HOUR FROM c.ts_ist) < 4 AS is_night,
        c.ts_ist >= TIMESTAMP '2026-09-28 00:00:00' AS since_launch
    FROM clean c
    LEFT JOIN refunds r
        ON r.base_id = c.order_id
    WHERE c.status = 'DELIVERED'
),
delivered_cost AS (
    SELECT
        d.*,
        rc.rider_cost_per_order,
        0.22 * (d.gmv - d.discount) + d.delivery_fee - rc.rider_cost_per_order - 7 AS margin_before_store
    FROM delivered d
    JOIN cost_rider_by_hour rc
        ON rc.hour = d.hour_ist
),
since_launch AS (
    SELECT * FROM delivered_cost WHERE since_launch
),
night AS (
    SELECT * FROM since_launch WHERE is_night
),
day AS (
    SELECT * FROM since_launch WHERE NOT is_night
)
SELECT * FROM raw_counts;

-- Q1: delivered orders after cleaning, all 16 weeks
-- WITH ... same CTEs as above ...
-- SELECT COUNT(*) AS delivered_orders FROM delivered;

-- Q2: net GMV by city since launch, ranked
-- SELECT city_clean, SUM(net_gmv) AS net_gmv
-- FROM since_launch
-- GROUP BY city_clean
-- ORDER BY net_gmv DESC;

-- Q3: night share since launch
-- SELECT 100.0 * SUM(CASE WHEN is_night THEN 1 ELSE 0 END) / COUNT(*) AS night_share_pct
-- FROM since_launch;

-- Q4: AOV night vs day
-- SELECT is_night, AVG(gmv) AS aov
-- FROM since_launch
-- GROUP BY is_night;

-- Q5: on-time % night vs day
-- SELECT is_night,
--        100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END) AS ontime_pct
-- FROM since_launch
-- GROUP BY is_night;

-- Q6: contribution margin per order night vs day
-- Night store cost = 16 stores * 56 nights * 2300 = 2060800.
-- SELECT
--   (SELECT AVG(margin_before_store) FROM night) - 2060800.0 / (SELECT COUNT(*) FROM night) AS night_margin_per_order,
--   (SELECT AVG(margin_before_store) FROM day) AS day_margin_per_order;

-- Q7: city margin per night order
-- City store cost = 4 stores * 56 nights * 2300 = 515200.
-- SELECT city_clean,
--        COUNT(*) AS night_orders,
--        AVG(margin_before_store) - 515200.0 / COUNT(*) AS margin_per_night_order
-- FROM night
-- GROUP BY city_clean
-- ORDER BY margin_per_night_order ASC;

-- Q8: night repeat rate
-- WITH per_customer AS (
--   SELECT customer_id, COUNT(*) AS night_orders
--   FROM night
--   GROUP BY customer_id
-- )
-- SELECT 100.0 * AVG(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_rate_pct
-- FROM per_customer;

-- Q9: refund rate night vs day
-- SELECT is_night, 100.0 * SUM(refund_gmv) / SUM(gmv) AS refund_rate_pct
-- FROM since_launch
-- GROUP BY is_night;

-- Q10 and Q11: duplicates and UTC rows
-- SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_rows,
--        SUM(CASE WHEN source_system = 'legacy_pos' THEN 1 ELSE 0 END) AS utc_rows
-- FROM orders;

-- Q12: experiment night orders per assigned user and lift
-- WITH per_user AS (
--   SELECT e.customer_id, e.experiment_group, COUNT(n.order_id) AS night_orders
--   FROM experiment_assignment e
--   LEFT JOIN night n
--     ON n.customer_id = e.customer_id
--   GROUP BY e.customer_id, e.experiment_group
-- ),
-- group_avg AS (
--   SELECT experiment_group, COUNT(*) AS assigned_users, AVG(night_orders) AS night_orders_per_user
--   FROM per_user
--   GROUP BY experiment_group
-- )
-- SELECT *,
--        100.0 * (
--          MAX(CASE WHEN experiment_group = 'free_delivery' THEN night_orders_per_user END) /
--          MAX(CASE WHEN experiment_group = 'control' THEN night_orders_per_user END) - 1
--        ) AS lift_pct
-- FROM group_avg
-- GROUP BY experiment_group, assigned_users, night_orders_per_user;

-- Portfolio service and unit economics
SELECT COUNT(*) AS shipments, ROUND(100.0*AVG(on_time),2) AS on_time_pct,
       ROUND(AVG(cost_inr),2) AS cost_per_delivery, ROUND(SUM(cost_inr)/SUM(km),2) AS cost_per_km
FROM shipments;
-- Where does the largest number of failures occur?
SELECT lane, late_count, ROUND(late_per_100,2) AS late_per_100
FROM lane_baseline ORDER BY late_count DESC;
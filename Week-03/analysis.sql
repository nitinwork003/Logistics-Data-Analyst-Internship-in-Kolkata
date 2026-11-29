-- Window function shows month-over-month movement in percentage points
SELECT month, volume, ROUND(on_time_pct,2) AS on_time_pct,
 ROUND(on_time_pct-LAG(on_time_pct) OVER (ORDER BY month),2) AS change_pp FROM monthly;
-- Compare peak and nonpeak on the same lane
SELECT a.lane, a.shipments AS peak_n,b.shipments AS nonpeak_n,
 ROUND(a.avg_min-b.avg_min,2) AS peak_extra_min, ROUND(b.on_time_pct-a.on_time_pct,2) AS service_gap_pp
FROM segments a JOIN segments b ON a.lane=b.lane WHERE a.peak=1 AND b.peak=0 ORDER BY service_gap_pp DESC;
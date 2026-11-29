-- Compare validation candidates without using the final holdout
SELECT model, ROUND(AVG(mae),2) AS mean_fold_mae FROM cv GROUP BY model ORDER BY mean_fold_mae;
-- Segment errors in the final holdout
SELECT lane,COUNT(*) AS n, ROUND(AVG(ABS(error_min)),2) AS mae,ROUND(AVG(error_min),2) AS bias
FROM predictions GROUP BY lane;
-- Check that the dispatch plan respects the capacity limit
SELECT date,SUM(selected) AS slots_used,SUM(late_min) AS original_late_minutes
FROM predictions GROUP BY date ORDER BY date;
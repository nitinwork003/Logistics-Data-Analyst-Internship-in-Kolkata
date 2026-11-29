-- Reconcile raw rows to the retained shipment population
SELECT (SELECT COUNT(*) FROM raw) AS received,
 (SELECT COUNT(*)-COUNT(DISTINCT id) FROM raw) AS duplicate_copies,
 (SELECT COUNT(*) FROM quarantine) AS rejected,
 (SELECT COUNT(*) FROM shipments) AS retained;
-- Review weight imputations by service area
SELECT lane, COUNT(*) AS shipments, SUM(kg_imputed) AS weights_filled,
 ROUND(100.0*AVG(kg_imputed),2) AS filled_pct FROM shipments GROUP BY lane;
-- Retain the original invalid values for source-system follow-up
SELECT id,date,km,actual_min,reason FROM quarantine ORDER BY date,id;
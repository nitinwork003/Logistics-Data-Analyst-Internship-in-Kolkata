# Week 4 · ETA prediction and priority allocation

Open **Week_4_Report.docx** for the assignment submission. It contains methods, numeric examples, embedded figures and conclusions. All shipments are simulated. cv.csv contains each date-block score. holdout.csv contains final metrics. predictions.csv contains each allocation and counterfactual duration; scenarios.csv compares policies.

## Explore without running code

* Open `outputs/Review.xlsx` and use the header filters; the query sheets contain the executed SQL results.
* Open `outputs/analysis.sqlite` in a SQLite viewer and execute `analysis.sql` statement by statement.
* Extract the whole project. In Power BI Desktop on Windows open `power_bi/Logistics.pbip` and select Refresh to load the included snapshot. Keep the .Report and .SemanticModel folders beside the project. Two visuals and DAX measures are defined. The Power Query source embeds a compressed CSV and requires no external database. Power BI Desktop rendering was not tested here.
* To build the same visuals manually, import the CSV named in `power_bi/spec.json`, name the table Analysis, add each measure from Measures.dax separately, and use each charts entry as the category and value of a clustered bar chart.

## Reproduce

In this topic folder with Python 3.12, run:

```sh
python -m pip install -r requirements.txt
python python/run.py
python python/build_bi.py
```

The first script uses the bundled data and rewrites the analytical outputs. The second embeds the updated output into the Power BI project. The Word report documents the supplied dataset. Editing the data requires reviewing its narrative separately.

## Shipment data dictionary

| Field | Meaning |
|---|---|
| id, date | Unique shipment key and local dispatch date (YYYY-MM-DD). |
| lane | Kolkata service area. The four simulated lanes have distinct distance distributions. |
| km, kg | Planned road distance in km and parcel weight in kg. |
| peak, rain | Binary booking-time indicators for a peak window and forecast rain; 1 means yes. |
| promise_min, actual_min | Allowed and observed minutes from dispatch to delivery. |
| cost_inr | Simulated shipment transport cost in rupees. |
| kg_imputed | 1 when the missing parcel weight was replaced with its service-area median. |
| km_scaled | Min–max normalized distance across retained records, for descriptive analysis only. |
| on_time, late_min | 1 when actual ≤ promise, and max(actual − promise, 0) minutes. |


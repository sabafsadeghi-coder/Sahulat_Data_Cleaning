# Sahulat Data Intelligence

An interactive Streamlit application for exploring Sahulat's booking, customer, and payment data. The project preserves the original data-cleaning assignment deliverables: source and cleaned CSVs, a repeatable cleaning workflow, before/after quality reporting, and the booking status, area, and price visualizations.

## Application

The dashboard includes:

- **Dashboard Overview** — filtered booking, customer, and payment KPIs; booking status, booking trend, and top-area charts.
- **Dataset Overview** — dimensions, schema, types, per-column unique counts, numeric summaries, previews, and CSV download.
- **Data Quality** — missing cells, exact duplicates, empty columns, and source-versus-cleaned comparisons.
- **Cleaning Results** — applied rules and reproducible before/after counts.
- **Statistical Insights** — distributions for real numeric and categorical fields, including booking price statistics and IQR outliers.

The sidebar provides booking area, status, and date filters. **Refresh cleaned datasets** reruns the same pipeline used by the command-line scripts. Original `*_messy.csv` source files are read only.

## Datasets

| Dataset | Source columns | Source records |
| --- | ---: | ---: |
| Bookings | 10 | 8,133 |
| Customers | 9 | 1,225 |
| Payments | 6 | 5,088 |

These counts describe the current files. Dataset contents are loaded from the CSVs rather than embedded as dashboard constants.

## Cleaning approach

- Remove exact duplicate rows before applying transformations, then remove any additional exact duplicates created by normalization.
- Normalize area spelling and whitespace consistently.
- Consolidate case and spacing variants of known booking statuses into their existing labels.
- Parse the source ISO dates with month-first behavior, preserving time-of-day where it exists and avoiding day/month swaps.
- Convert booking prices to numeric, treat negative or invalid prices as missing, and impute them with the valid median.
- Convert payment amounts to numeric PKR values.
- Mark missing customer emails as `Not provided`; never copy another person's email into a record.
- Retain valid high booking prices. The dashboard flags IQR outliers for analysis without silently deleting them.

## Run locally

Python 3.10 or later is recommended.

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

To regenerate cleaned CSV files without opening the dashboard:

```powershell
python prepare_dashboard_data.py
```

The equivalent full cleaning report is available with:

```powershell
python data_cleaning.py
```

Both commands write only `bookings_cleaned.csv`, `customers_cleaned.csv`, and `payments_cleaned.csv` in the project directory.

## Project files

- `app.py` — Streamlit dashboard and interactive visualizations.
- `data_cleaning.py` — reusable cleaning functions and command-line report.
- `prepare_dashboard_data.py` — small data-refresh entry point used by the dashboard workflow.
- `*_messy.csv` — original source data.
- `*_cleaned.csv` — generated, dashboard-ready data.

## Author and project

Saba Fatima · FemHack 2026 × Sahulat · AI & Data Science track · Batch 16

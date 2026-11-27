# Manufacturing BI Demo

A small, reproducible manufacturing production and quality analytics demo using Python, PostgreSQL, SQL, Power Query, DAX, and Power BI Desktop.

All records are synthetic; no real company or production data is used.

![Actual Power BI report screenshot](docs/report-preview.png)

## What it does

- Generates 90 days of simulated production batches for three production lines, three products, and two shifts.
- Validates field values, removes a duplicate and two invalid records, and loads clean data into PostgreSQL.
- Uses SQL aggregation and six DAX measures to analyze output, defects, yield, and cost.
- Provides an interactive Power BI report with month, line, and product slicers, four KPI cards, daily trends, comparison charts, and a summary table.

## Run locally

1. Install [Power BI Desktop](https://powerbi.microsoft.com/desktop/) on Windows.
2. Open ManufacturingBI.pbip, then choose Home > Refresh. The default Power Query source is an embedded snapshot of the cleaned data, so the report does not require a running database.
3. To run the PostgreSQL example independently, use Docker Compose from the repository root:

   ~~~sh
   docker compose up -d --wait
   docker compose exec -T postgres psql -U bi_demo -d manufacturing < sql/02-analysis.sql
   ~~~

4. To try the optional PostgreSQL source in Power BI, open Transform data > Production > Advanced Editor, use the expression in power-query/postgresql.m, and authenticate with the local demo credentials defined in compose.yaml. The database is bound to localhost only. Verified end-to-end: the installed Power BI Npgsql provider (4.0.17) authenticated to PostgreSQL 18.6; Power Query previewed all 540 records, a fresh PostgreSQL-source PBIP report refreshed successfully, and its DAX KPIs and Line C slicer matched the SQL results. First-time use requires explicit approval of the native SQL query (Edit Permissions). Approve only the supplied read-only SELECT; do not disable native query security globally. See [PostgreSQL validation](docs/postgresql-validation.md).
5. To regenerate source files and synthetic data, run python3 build_demo.py in a fresh copy of the repository; the generator overwrites generated report/model files.

## Verified results

| Metric | All production lines | Line C only |
|---|---:|---:|
| Output | 507,571 | 179,237 |
| Defective units | 12,594 | 6,310 |
| Yield | 97.52% | 96.48% |

Total cost: CNY 2,692,141.45. ETL: 543 input records, 540 valid records, 3 rejected records.

The SQL analysis identifies an intentionally simulated increase in Line C's defect rate in the weeks starting September 14 and September 21, 2026 (5.67% and 5.23%). Yield and defect rates are weighted by output quantity.

Verified on Power BI Desktop 2.160.1151.0 and PostgreSQL 18. Both the embedded-data report and the PostgreSQL-source validation report loaded, refreshed, and responded to interactive filtering; the filters were then cleared. See data/sql-analysis.txt for the executed SQL results.

## Project layout

- ManufacturingBI.pbip / ManufacturingBI.Report / ManufacturingBI.SemanticModel: native Power BI project
- build_demo.py: deterministic synthetic data, ETL, and initial report generation
- data/: raw and clean CSV, rejected rows, expected KPIs, SQL results
- sql/: database schema, constraints, import and analytics
- power-query/: embedded and PostgreSQL M expressions and DAX measures
- compose.yaml: local PostgreSQL environment
- docs/report-preview.png: screenshot of the actual Power BI report

This is a small practice project, not a production data warehouse.

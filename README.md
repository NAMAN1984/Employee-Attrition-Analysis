# Project 10 — Employee Attrition Analysis

ABES BTech Data Analyst project using the IBM HR Analytics Employee Attrition & Performance sample. The deliverables include reproducible Python cleaning and EDA, Oracle schema/load/analysis scripts, and import-ready Power BI data/theme/measures. A Power BI `.pbix` is not included because Power BI Desktop is not installed in the build environment; see [`powerbi/BUILD_DASHBOARD.md`](powerbi/BUILD_DASHBOARD.md) to produce it.

## Dataset

`data/WA_Fn-UseC_-HR-Employee-Attrition.csv` is the public 1,470-row, 35-column IBM sample. The source is [IamVasil's public GitHub copy](https://github.com/IamVasil/IBM-HR-Analytics-Employee-Attrition-Performance/blob/main/WA_Fn-UseC_-HR-Employee-Attrition.csv). It is a fictional benchmark dataset, not live company HR data. The analysis preserves the employee grain and original salary values.

## Run the Python analysis

```powershell
python --version  # Python 3.10 or newer
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python analysis.py
```

Outputs are written to `outputs/`: cleaned employee data, quality profile, department/tenure/salary/gender summaries, an independent manual department-rate audit, and JSON results. `powerbi/employee_attrition.csv` is the import-ready model table. Charts are written to `powerbi/assets/`.

## Verified findings

The generated [`KEY_INSIGHTS.md`](outputs/KEY_INSIGHTS.md) is chart-supported by three dark-theme charts in `powerbi/assets/`. On this dataset, overall attrition is **237/1,470 (16.12%)**. Sales is highest by department (**92/446, 20.63%**); employees with 0–1 years at the company have **75/215 (34.88%)** attrition; and the under-5k salary band has **163/749 (21.76%)**. The manual audit separately recomputes department numerator/denominator rates. These differences are descriptive, not causal.

## Data treatment and definitions

- Attrition rate = number of `Attrition = Yes` employees / all employees in that group. Each row represents one employee; the script asserts unique `EmployeeNumber`.
- Missing `YearsAtCompany` remains missing. It is not filled using total working years or manager tenure. Tenure group summaries exclude missing tenure; Oracle shows an explicit `Unknown` group. The quality report records missingness.
- Monthly income is never dropped or winsorized. The script reports Tukey IQR outlier flags (1.5×IQR) as diagnostics while preserving all original values. Salary bands use fixed thresholds: under 5,000; 5,000–9,999; 10,000+.
- Groups with one employee use the same numerator/denominator formula, yielding a valid 0% or 100% rate. No minimum group-size filter is applied.

## Oracle

From the project root, connect to your Oracle 12c+ service using SQL*Plus (or SQLcl). For example, the command below prompts for the database password; replace the connection placeholder with your service:

```powershell
sqlplus USERNAME@//HOST:1521/SERVICE
```

At the SQL prompt, run the schema and staging-table scripts once in a new project schema:

```sql
@sql/01_schema.sql
@sql/02_load.sql
EXIT
```

The Python run generates `sql/employee_attrition_load.csv`. From PowerShell at the project root, with Oracle Client and SQL*Loader configured, load the stage table (SQL*Loader prompts for the password):

```powershell
sqlldr USERNAME@//HOST:1521/SERVICE control=sql/employee_attrition.ctl log=sql/load.log bad=sql/load.bad
```

Reconnect with SQL*Plus, transfer the staged rows into the analysis table, then run the queries:

```sql
@sql/03_transfer.sql
@sql/03_analysis.sql
EXIT
```

This load sequence is for a fresh schema: the primary key intentionally stops duplicate employee loads. No Oracle server/client was available in the build environment, so live database execution could not be performed; use the row-count and manual audit queries after loading.

## Power BI

Follow [`powerbi/BUILD_DASHBOARD.md`](powerbi/BUILD_DASHBOARD.md). It specifies the department and gender slicers, KPI cards, and department/tenure/salary charts and uses the included premium dark theme. Save the finished report as `Employee_Attrition_Analysis.pbix`.

## Files

- `analysis.py` — clean, derive, aggregate, manually verify, and chart.
- `sql/` — Oracle schema, SQL*Loader control, staging/load instructions, and analysis queries.
- `powerbi/` — report source data, theme, DAX measures, build steps, chart assets.
- `outputs/` — generated after running the Python analysis.

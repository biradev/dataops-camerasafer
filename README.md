# CameraSafer – DataOps Project

## Context
This project demonstrates a DataOps pipeline focused on data reliability,
observability, and operational monitoring in a cloud environment.

## Architecture
Data flow:
CSV source data
→ AWS RDS, PostgreSQL
→ dbt transformations
→ Great Expectations data quality checks
→ Prefect orchestration with retries
→ Slack alerting
→ Azure SQL Database
→ Metabase dashboards

## Data Quality
- dbt tests (not_null, unique, referential integrity)
- Great Expectations validation suites on product data

## Orchestration & Monitoring
- Prefect used to orchestrate data workflows
- Slack notifications triggered on validation or pipeline failures

## Observability
- Validation results stored as JSON
- Metabase dashboards:
  - Product data quality
  - Data volume and freshness monitoring

## Technologies
- SQL, Python
- dbt Core
- Great Expectations
- Prefect
- Metabase
- AWS RDS, Azure SQL, PostgreSQL
- Git / GitHub

## Dashboards
- data_quality.sql
- data_freshness.sql
- README.md

## Screenshots
![Metabase – Data Quality Dashboard](screenshots/data_quality.png)
![Metabase – Data volume Dashboard](screenshots/volume_freshness.png)
![Slack Alert](screenshots/slack_alert.png)





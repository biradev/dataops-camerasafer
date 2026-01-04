# Data Observability – SQL Queries

This folder contains SQL queries used to compute operational KPIs for data quality, freshness and volume monitoring.
The focus is on reliability, clarity and maintainability rather than query complexity.

## Purpose

The goal is to support a DataOps / Run context by providing:
- Visibility on data quality issues
- Early detection of anomalies
- Freshness monitoring to ensure SLA compliance

These queries are designed to be:
- Simple and readable
- Easy to maintain
- Directly usable in dashboards and alerting tools

## Files

### data_quality.sql
Queries to detect:
- Null values on critical fields
- Business anomalies (negative stock)
- Invalid product price 

### data_freshness.sql
Queries to monitor:
- Total products volume
- Recently updated products
- Average days of product update

## Usage

These queries are used in Metabase dashboards to provide:
- Data Quality overview
- Data Freshness indicators

They can also be reused in:
- Automated alerting
- Incident analysis
- RCA documentation

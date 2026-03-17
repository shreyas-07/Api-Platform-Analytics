# Project Alignment: Netflix Analytics Engineering Intern

This document maps project components to the Netflix Analytics Engineering intern role requirements.

## Role Requirements → Project Implementation

### 1. Data Pipelines for Large/Complex Datasets

| Requirement | Implementation |
|-------------|----------------|
| Designing & building data pipelines | `pipelines/ingest.py`, `pipelines/transform.py` – multi-stage ETL |
| Collecting from various sources | Ingest layer supports CSV; extensible to Kafka, S3, APIs |
| Processing & analyzing | Staging → Intermediate → Mart layers with type safety |

### 2. Foundational Data Models & Productization

| Requirement | Implementation |
|-------------|----------------|
| Defining foundational data models | `models/staging/`, `models/intermediate/`, `models/marts/` |
| Productization of analytical tools | Mart tables (`fct_daily_health`, `fct_anomalies`) ready for dashboards |

### 3. Request Patterns, Anomaly Detection & Recommendations

| Requirement | Implementation |
|-------------|----------------|
| Analyzing request patterns | `int_request_metrics` – hourly aggregates by endpoint/device |
| Identifying new signals | Volume, latency (p50/p95), error rate metrics |
| Anomaly detection | `pipelines/anomaly.py` – Z-score & IQR methods |
| Quantified impact | Z-scores, expected vs observed, severity classification |

### 4. Data Visualizations & Dashboards

| Requirement | Implementation |
|-------------|----------------|
| Creating insightful visualizations | `dashboards/streamlit_app.py` – Plotly charts |
| Helping stakeholders act on data | Health status, anomaly explorer, time-series views |
| Tableau-style tooling | Streamlit used here; same mart tables can feed Tableau |

### 5. Cross-Functional Collaboration

| Requirement | Implementation |
|-------------|----------------|
| Collaborating with engineers | Clean interfaces, config-driven (`config/settings.yaml`) |
| Iterating on design | Modular pipelines, testable components |
| Gathering feedback | Dashboard filters for endpoint/device drill-down |

### 6. Communicating Insights & Cascading to Stakeholders

| Requirement | Implementation |
|-------------|----------------|
| Key insights | Overview metrics, health status, anomaly counts |
| Dashboards for wide stakeholders | Single Streamlit app with filters |
| Actionable outputs | `fct_anomalies` for alerting; health status for ops |

## Domain Relevance

- **Device ecosystem health**: Metrics by `device_type` (web, ios, android, tv, api_client)
- **Product feature reliability**: Latency and error rate by endpoint
- **Engineering operational efficiency**: Anomaly detection for proactive monitoring
- **Platform scale**: Designed for high-volume request data

## How to Present in Your Application

1. **Portfolio link**: Share the GitHub repo URL
2. **Highlight**: End-to-end ownership (pipelines → models → dashboards)
3. **Mention**: Data-driven anomaly detection and quantified impact
4. **Connect**: Interest in device ecosystem and platform-scale analytics

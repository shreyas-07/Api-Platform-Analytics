# API Platform Analytics

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A production-ready analytics engineering project for monitoring, anomaly detection, and actionable insights on API usage at scale. Built to demonstrate end-to-end analytics capabilities relevant to platform engineering, device ecosystem health, and operational efficiency.

## 🎯 Project Overview

This project simulates the type of analytics work done at scale for platform teams—monitoring API request patterns, detecting anomalies, assessing ecosystem health, and driving data-informed decisions. It showcases:

- **Data Pipeline Design**: Multi-stage ETL for collecting and processing high-volume request data
- **Foundational Data Models**: Staging, intermediate, and mart layers following analytics best practices
- **Anomaly Detection**: Statistical methods to identify unusual patterns and operational risks
- **Actionable Dashboards**: Visualizations to cascade insights to stakeholders
- **Cross-Functional Readiness**: Clean interfaces for engineers and product managers

## 📁 Project Structure

```
api-platform-analytics/
├── README.md
├── requirements.txt
├── config/
│   └── settings.yaml
├── data/
│   ├── raw/           # Raw ingested data
│   ├── staging/       # Cleaned, typed data
│   └── marts/         # Analytics-ready aggregates
├── models/            # Data model definitions (dbt-style)
│   ├── staging/
│   ├── intermediate/
│   └── marts/
├── pipelines/
│   ├── ingest.py      # Data collection pipeline
│   ├── transform.py   # Transformation pipeline
│   └── anomaly.py     # Anomaly detection pipeline
├── dashboards/
│   └── streamlit_app.py
├── scripts/
│   ├── generate_sample_data.py
│   └── run_full_pipeline.py
└── tests/
    └── test_pipelines.py
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- pip or conda

### Installation

```bash
git clone https://github.com/YOUR_USERNAME/api-platform-analytics.git
cd api-platform-analytics

# Recommended: use a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### Generate Sample Data & Run Pipeline

```bash
# Generate synthetic API request data
python scripts/generate_sample_data.py

# Run full analytics pipeline (ingest → transform → anomaly detection)
python scripts/run_full_pipeline.py
```

### Launch Dashboard

```bash
streamlit run dashboards/streamlit_app.py
```

## 📊 Key Features

### 1. Data Pipelines

- **Ingest**: Simulates collection from multiple sources (API logs, device telemetry)
- **Transform**: Type casting, deduplication, enrichment with derived metrics
- **Anomaly Detection**: Z-score and IQR-based detection for request volume, latency, error rates

### 2. Data Models

| Layer | Purpose |
|-------|---------|
| **Staging** | Raw data cleaned and typed |
| **Intermediate** | Business logic, joins, aggregations |
| **Mart** | Final analytics-ready tables for dashboards |

### 3. Anomaly Detection

- Request volume spikes by endpoint and device type
- Latency degradation detection
- Error rate anomalies
- Configurable sensitivity thresholds

### 4. Dashboards

- **Overview**: Key metrics, trend lines, health indicators
- **Anomaly Explorer**: Drill-down into detected anomalies
- **Request Patterns**: Time-series and distribution analysis

## 🛠 Tech Stack

- **Python** (pandas, numpy) - Data processing
- **SQLite** - Lightweight analytics storage
- **Streamlit** - Interactive dashboards
- **PyYAML** - Configuration management
- **pytest** - Testing

## 📈 Use Cases

- Monitor API usage for abuse or unusual patterns
- Assess device ecosystem health via request success rates
- Measure product feature reliability through latency and error metrics
- Enable engineering teams with self-serve analytics

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🚢 Pushing to GitHub

```bash
# Initialize git (if not already)
git init
git add .
git commit -m "Initial commit: API Platform Analytics"

# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/api-platform-analytics.git
git branch -M main
git push -u origin main
```

## 🧪 Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

---

*Built as a portfolio project demonstrating analytics engineering skills for platform-scale applications.*

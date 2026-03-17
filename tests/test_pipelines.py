"""
Pipeline unit tests.
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipelines.transform import build_staging, build_intermediate, build_mart_daily_health
from pipelines.anomaly import detect_anomalies_zscore, run_anomaly_detection


@pytest.fixture
def sample_raw_data():
    """Sample raw API request data."""
    return pd.DataFrame({
        "request_id": ["r1", "r2", "r3", "r4", "r5"],
        "timestamp": pd.date_range("2024-01-01", periods=5, freq="h"),
        "endpoint": ["/v1/chat", "/v1/chat", "/v1/embeddings", "/v1/chat", "/v1/embeddings"],
        "device_type": ["web", "ios", "web", "android", "web"],
        "status_code": [200, 200, 500, 200, 429],
        "latency_ms": [100, 150, 200, 120, 180],
        "token_count": [100, 200, 50, 150, 80],
        "user_id": ["u1", "u2", "u3", "u4", "u5"],
        "region": ["us-west"] * 5,
    })


def test_build_staging(sample_raw_data):
    """Staging layer cleans and types correctly."""
    staging = build_staging(sample_raw_data)
    assert "request_timestamp" in staging.columns
    assert staging["status_code"].dtype in [np.int64, "Int64"]
    assert len(staging) <= len(sample_raw_data)


def test_build_intermediate(sample_raw_data):
    """Intermediate layer aggregates correctly."""
    staging = build_staging(sample_raw_data)
    intermediate = build_intermediate(staging)
    assert "metric_hour" in intermediate.columns
    assert "request_count" in intermediate.columns
    assert "error_rate_pct" in intermediate.columns
    assert intermediate["request_count"].sum() == len(staging)


def test_build_mart_daily_health(sample_raw_data):
    """Mart layer produces health status."""
    staging = build_staging(sample_raw_data)
    intermediate = build_intermediate(staging)
    mart = build_mart_daily_health(intermediate)
    assert "health_status" in mart.columns
    assert set(mart["health_status"]) <= {"healthy", "warning", "critical"}


def test_detect_anomalies_zscore():
    """Z-score detection identifies outliers."""
    series = pd.Series([1, 2, 2, 2, 2, 2, 2, 2, 2, 100])
    is_anom, z_scores = detect_anomalies_zscore(series, threshold=3.0)
    assert is_anom.sum() >= 1
    assert z_scores.iloc[-1] > 3

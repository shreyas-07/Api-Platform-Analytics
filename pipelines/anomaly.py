"""
Anomaly Detection Pipeline
Identifies unusual patterns in request volume, latency, and error rates.
Supports operational alerting and security monitoring.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import yaml


def load_config() -> dict:
    """Load pipeline configuration."""
    config_path = Path(__file__).parent.parent / "config" / "settings.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def detect_anomalies_zscore(
    series: pd.Series, threshold: float = 3.0
) -> tuple[pd.Series, pd.Series]:
    """
    Z-score based anomaly detection.
    Returns (is_anomaly, z_scores).
    """
    mean = series.mean()
    std = series.std()
    if std == 0:
        return pd.Series(False, index=series.index), pd.Series(0, index=series.index)
    z_scores = np.abs((series - mean) / std)
    is_anomaly = z_scores > threshold
    return is_anomaly, z_scores


def detect_anomalies_iqr(series: pd.Series, multiplier: float = 1.5) -> pd.Series:
    """IQR-based outlier detection (robust to skew)."""
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - multiplier * iqr
    upper = q3 + multiplier * iqr
    return (series < lower) | (series > upper)


def run_anomaly_detection(
    metrics_df: pd.DataFrame = None,
    config: dict = None,
) -> pd.DataFrame:
    """
    Run anomaly detection on request metrics.
    Detects anomalies in request_count, avg_latency_ms, error_rate_pct.
    """
    if config is None:
        config = load_config()
    cfg = config.get("anomaly_detection", {})
    threshold = cfg.get("z_score_threshold", 3.0)
    min_samples = cfg.get("min_samples", 10)

    if metrics_df is None:
        base = Path(__file__).parent.parent
        int_path = base / "data" / "staging" / "int_request_metrics.parquet"
        if not int_path.exists():
            int_path = base / "data" / "staging" / "int_request_metrics.csv"
        if not int_path.exists():
            raise FileNotFoundError("Run transform pipeline first.")
        metrics_df = pd.read_parquet(int_path) if int_path.suffix == ".parquet" else pd.read_csv(int_path)

    results = []
    for (endpoint, device_type), group in metrics_df.groupby(["endpoint", "device_type"]):
        if len(group) < min_samples:
            continue

        group = group.sort_values("metric_hour").reset_index(drop=True)

        for metric_col, metric_type in [
            ("request_count", "volume"),
            ("avg_latency_ms", "latency"),
            ("error_rate_pct", "error_rate"),
        ]:
            if metric_col not in group.columns:
                continue
            series = group[metric_col]
            is_anom, z_scores = detect_anomalies_zscore(series, threshold)
            expected = series.mean()

            for idx in np.where(is_anom)[0]:
                row = group.iloc[idx]
                z = z_scores.iloc[idx]
                severity = "critical" if z > 4 else "high" if z > 3 else "medium"
                results.append(
                    {
                        "metric_hour": row["metric_hour"],
                        "endpoint": endpoint,
                        "device_type": device_type,
                        "metric_type": metric_type,
                        "observed_value": row[metric_col],
                        "expected_value": expected,
                        "z_score": round(float(z), 2),
                        "anomaly_severity": severity,
                        "detected_at": datetime.utcnow().isoformat(),
                    }
                )

    anomalies_df = pd.DataFrame(results)
    if len(anomalies_df) > 0:
        output_path = Path(__file__).parent.parent / "data" / "marts"
        output_path.mkdir(parents=True, exist_ok=True)
        out_file = output_path / "fct_anomalies.parquet"
        try:
            anomalies_df.to_parquet(out_file, index=False)
        except ImportError:
            anomalies_df.to_csv(output_path / "fct_anomalies.csv", index=False)
    return anomalies_df


if __name__ == "__main__":
    run_anomaly_detection()

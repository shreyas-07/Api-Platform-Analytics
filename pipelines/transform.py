"""
Transform Pipeline - Data Modeling
Implements staging, intermediate, and mart layers.
Follows analytics engineering best practices for data productization.
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
import yaml


def load_config() -> dict:
    """Load pipeline configuration."""
    config_path = Path(__file__).parent.parent / "config" / "settings.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def build_staging(df: pd.DataFrame) -> pd.DataFrame:
    """
    Staging layer: stg_api_requests
    Cleans and types raw data per model definition.
    """
    staging = df.copy()
    staging["request_timestamp"] = pd.to_datetime(staging["timestamp"])
    staging["status_code"] = pd.to_numeric(staging["status_code"], errors="coerce").astype("Int64")
    staging["latency_ms"] = pd.to_numeric(staging["latency_ms"], errors="coerce")
    staging["token_count"] = pd.to_numeric(staging["token_count"], errors="coerce").fillna(0).astype(int)

    # Filter valid records
    staging = staging[
        staging["request_timestamp"].notna()
        & staging["endpoint"].notna()
        & (staging["status_code"] >= 100)
        & (staging["status_code"] < 600)
    ]
    return staging.rename(columns={"request_id": "request_id"})


def build_intermediate(staging: pd.DataFrame) -> pd.DataFrame:
    """
    Intermediate layer: int_request_metrics
    Hourly aggregates by endpoint and device type.
    """
    staging = staging.copy()
    staging["metric_hour"] = staging["request_timestamp"].dt.floor("h")

    metrics = (
        staging.groupby(["metric_hour", "endpoint", "device_type"])
        .agg(
            request_count=("request_id", "count"),
            avg_latency_ms=("latency_ms", "mean"),
            p50_latency_ms=("latency_ms", lambda x: x.quantile(0.5)),
            p95_latency_ms=("latency_ms", lambda x: x.quantile(0.95)),
            error_count=("status_code", lambda x: (x >= 400).sum()),
        )
        .reset_index()
    )
    metrics["error_rate_pct"] = (metrics["error_count"] / metrics["request_count"]) * 100
    return metrics


def build_mart_daily_health(intermediate: pd.DataFrame) -> pd.DataFrame:
    """
    Mart layer: fct_daily_health
    Daily health metrics for dashboards.
    """
    intermediate = intermediate.copy()
    intermediate["report_date"] = intermediate["metric_hour"].dt.date

    health = (
        intermediate.groupby(["report_date", "endpoint", "device_type"])
        .agg(
            total_requests=("request_count", "sum"),
            avg_latency_ms=("avg_latency_ms", "mean"),
            p95_latency_ms=("p95_latency_ms", "mean"),
            total_errors=("error_count", "sum"),
            avg_error_rate_pct=("error_rate_pct", "mean"),
        )
        .reset_index()
    )

    def health_status(row):
        if row["avg_error_rate_pct"] > 5:
            return "critical"
        if row["avg_error_rate_pct"] > 1:
            return "warning"
        return "healthy"

    health["health_status"] = health.apply(health_status, axis=1)
    return health


def run_transform(input_path: Path = None, output_dir: Path = None) -> dict:
    """
    Run full transform pipeline.
    Returns paths to staging, intermediate, and mart outputs.
    """
    config = load_config()
    base = Path(__file__).parent.parent

    if input_path is None:
        raw_path = base / config["pipeline"]["raw_data_path"]
        parquet_files = list(raw_path.glob("*.parquet"))
        if not parquet_files:
            parquet_files = list(raw_path.glob("*.csv"))
        if not parquet_files:
            raise FileNotFoundError("No input data found. Run ingest first.")
        input_path = max(parquet_files, key=lambda p: p.stat().st_mtime)

    staging_dir = base / config["pipeline"].get("staging_path", "data/staging")
    marts_dir = base / config["pipeline"].get("marts_path", "data/marts")
    staging_dir.mkdir(parents=True, exist_ok=True)
    marts_dir.mkdir(parents=True, exist_ok=True)

    # Load
    if input_path.suffix == ".parquet":
        df = pd.read_parquet(input_path)
    else:
        df = pd.read_csv(input_path)

    # Transform layers
    staging = build_staging(df)
    intermediate = build_intermediate(staging)
    mart_health = build_mart_daily_health(intermediate)

    # Persist (use CSV if parquet unavailable)
    def _save(df, path):
        if path.suffix == ".parquet":
            try:
                df.to_parquet(path, index=False)
            except ImportError:
                path = path.with_suffix(".csv")
                df.to_csv(path, index=False)
        else:
            df.to_csv(path, index=False)
        return path

    staging_path = staging_dir / "stg_api_requests.parquet"
    int_path = staging_dir / "int_request_metrics.parquet"
    mart_path = marts_dir / "fct_daily_health.parquet"

    staging_path = _save(staging, staging_path)
    int_path = _save(intermediate, int_path)
    mart_path = _save(mart_health, mart_path)

    return {
        "staging": staging_path,
        "intermediate": int_path,
        "mart_health": mart_path,
        "intermediate_df": intermediate,
    }


if __name__ == "__main__":
    run_transform()

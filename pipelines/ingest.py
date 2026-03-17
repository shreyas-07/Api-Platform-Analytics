"""
Ingest Pipeline - Data Collection
Collects and loads raw API request data from various sources.
Simulates the data collection layer for platform-scale analytics.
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


def ingest_from_csv(source_path: Path) -> pd.DataFrame:
    """
    Ingest raw data from CSV file.
    In production, this would connect to Kafka, S3, or API endpoints.
    """
    df = pd.read_csv(source_path)
    df["ingested_at"] = datetime.utcnow().isoformat()
    return df


def validate_raw_data(df: pd.DataFrame) -> pd.DataFrame:
    """Basic validation: drop rows with critical nulls."""
    required_cols = ["request_id", "timestamp", "endpoint", "status_code"]
    for col in required_cols:
        if col in df.columns:
            df = df.dropna(subset=[col])
    return df


def run_ingest(source_path: Path = None, output_path: Path = None) -> Path:
    """
    Run the ingest pipeline.
    Returns path to ingested raw data.
    """
    config = load_config()
    raw_path = Path(config["pipeline"]["raw_data_path"])
    raw_path.mkdir(parents=True, exist_ok=True)

    if source_path is None:
        # Look for latest raw file
        csv_files = list(raw_path.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(
                "No raw data found. Run scripts/generate_sample_data.py first."
            )
        source_path = max(csv_files, key=lambda p: p.stat().st_mtime)

    df = ingest_from_csv(source_path)
    df = validate_raw_data(df)

    if output_path is None:
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M")
        try:
            output_path = raw_path / f"ingested_{ts}.parquet"
            df.to_parquet(output_path, index=False)
        except ImportError:
            output_path = raw_path / f"ingested_{ts}.csv"
            df.to_csv(output_path, index=False)
    else:
        if output_path.suffix == ".parquet":
            df.to_parquet(output_path, index=False)
        else:
            df.to_csv(output_path, index=False)
    return output_path


if __name__ == "__main__":
    run_ingest()

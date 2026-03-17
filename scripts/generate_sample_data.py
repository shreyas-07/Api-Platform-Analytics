"""
Generate Sample API Request Data
Creates synthetic data for pipeline development and demonstration.
Simulates API request patterns across devices and endpoints.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import uuid
import yaml


def load_config() -> dict:
    """Load configuration."""
    config_path = Path(__file__).parent.parent / "config" / "settings.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def generate_requests(
    num_records: int = 10000,
    date_range_days: int = 30,
    endpoints: list = None,
    device_types: list = None,
) -> pd.DataFrame:
    """Generate synthetic API request data with realistic patterns."""
    if endpoints is None:
        endpoints = ["/v1/chat/completions", "/v1/embeddings", "/v1/completions", "/v1/moderations"]
    if device_types is None:
        device_types = ["web", "ios", "android", "tv", "api_client"]

    np.random.seed(42)
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=date_range_days)

    records = []
    for _ in range(num_records):
        ts = start_date + timedelta(
            seconds=np.random.uniform(0, date_range_days * 24 * 3600)
        )
        endpoint = np.random.choice(endpoints, p=[0.5, 0.2, 0.2, 0.1])
        device = np.random.choice(device_types, p=[0.3, 0.25, 0.25, 0.1, 0.1])

        # Realistic latency (ms) - chat/completions slower
        base_latency = 800 if "chat" in endpoint else 200
        latency = np.random.gamma(2, base_latency / 2)
        latency = max(50, min(latency, 30000))

        # Error rate ~2% baseline, higher for some devices
        error_prob = 0.03 if device == "tv" else 0.02
        status = np.random.choice(
            [200, 429, 500],
            p=[1 - error_prob, 0.005, error_prob - 0.005],
        )
        if np.random.random() > 0.98:
            status = np.random.choice([429, 500, 503])

        token_count = int(np.random.exponential(500)) if "chat" in endpoint else int(np.random.exponential(100))
        token_count = max(1, min(token_count, 8000))

        records.append(
            {
                "request_id": str(uuid.uuid4()),
                "timestamp": ts.isoformat(),
                "endpoint": endpoint,
                "device_type": device,
                "status_code": status,
                "latency_ms": round(latency, 2),
                "token_count": token_count,
                "user_id": f"user_{np.random.randint(1, 5000)}",
                "region": np.random.choice(["us-west", "us-east", "eu-west", "apac"], p=[0.4, 0.3, 0.2, 0.1]),
            }
        )

    # Inject some anomalies for detection demo
    n_anomalies = num_records // 100
    for i in np.random.choice(len(records), min(n_anomalies, len(records)), replace=False):
        r = records[i]
        if np.random.random() > 0.5:
            r["latency_ms"] = r["latency_ms"] * 5  # Latency spike
        else:
            r["status_code"] = 500  # Error spike

    return pd.DataFrame(records)


def main():
    config = load_config()
    cfg = config.get("data_generation", {})
    num_records = cfg.get("num_records", 10000)
    date_range_days = cfg.get("date_range_days", 30)
    endpoints = cfg.get("endpoints")
    device_types = cfg.get("device_types")

    df = generate_requests(
        num_records=num_records,
        date_range_days=date_range_days,
        endpoints=endpoints,
        device_types=device_types,
    )

    output_dir = Path(__file__).parent.parent / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "api_requests_sample.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df):,} records -> {output_path}")
    return output_path


if __name__ == "__main__":
    main()

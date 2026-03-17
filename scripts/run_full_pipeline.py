"""
Run Full Analytics Pipeline
Orchestrates: Ingest -> Transform -> Anomaly Detection
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipelines.ingest import run_ingest
from pipelines.transform import run_transform
from pipelines.anomaly import run_anomaly_detection


def main():
    print("=" * 50)
    print("API Platform Analytics - Full Pipeline")
    print("=" * 50)

    # 1. Ingest (use raw CSV if parquet doesn't exist)
    print("\n[1/3] Ingest...")
    try:
        raw_path = Path(__file__).parent.parent / "data" / "raw"
        csv_files = list(raw_path.glob("*.csv"))
        if csv_files:
            latest_csv = max(csv_files, key=lambda p: p.stat().st_mtime)
            ingested_path = run_ingest(source_path=latest_csv)
            print(f"  ✓ Ingest complete -> {ingested_path.name}")
        elif list(raw_path.glob("*.parquet")):
            # Already ingested
            ingested_path = max(raw_path.glob("*.parquet"), key=lambda p: p.stat().st_mtime)
            print(f"  ✓ Using existing ingest -> {ingested_path.name}")
        else:
            ingested_path = run_ingest()
            print(f"  ✓ Ingest complete -> {ingested_path.name}")
    except Exception as e:
        print(f"  ✗ Ingest failed: {e}")
        print("  Run: python scripts/generate_sample_data.py")
        sys.exit(1)

    # 2. Transform
    print("\n[2/3] Transform...")
    try:
        result = run_transform(input_path=ingested_path)
        print(f"  ✓ Staging: {result['staging'].name}")
        print(f"  ✓ Intermediate: {result['intermediate'].name}")
        print(f"  ✓ Mart (health): {result['mart_health'].name}")

        # 3. Anomaly Detection
        print("\n[3/3] Anomaly Detection...")
        anomalies = run_anomaly_detection(metrics_df=result.get("intermediate_df"))
        print(f"  ✓ Detected {len(anomalies)} anomalies")
        if len(anomalies) > 0:
            print(f"    Top: {anomalies.iloc[0]['metric_type']} @ {anomalies.iloc[0]['endpoint']}")
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print("\n" + "=" * 50)
    print("Pipeline complete. Run: streamlit run dashboards/streamlit_app.py")
    print("=" * 50)


if __name__ == "__main__":
    main()

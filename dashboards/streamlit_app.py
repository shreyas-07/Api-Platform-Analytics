"""
API Platform Analytics Dashboard
Interactive visualizations for stakeholders.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime


def _read_df(path: Path) -> pd.DataFrame:
    """Read parquet or csv."""
    if not path.exists():
        alt = path.with_suffix(".csv") if path.suffix == ".parquet" else path.with_suffix(".parquet")
        path = alt if alt.exists() else path
    if not path.exists():
        return pd.DataFrame()
    return pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path)


def load_data():
    """Load mart and anomaly data."""
    base = Path(__file__).parent.parent
    health_df = _read_df(base / "data" / "marts" / "fct_daily_health.parquet")
    anomaly_df = _read_df(base / "data" / "marts" / "fct_anomalies.parquet")
    metrics_df = _read_df(base / "data" / "staging" / "int_request_metrics.parquet")
    return health_df, anomaly_df, metrics_df


def main():
    st.set_page_config(
        page_title="API Platform Analytics",
        page_icon="🔒",
        layout="wide",
    )
    st.title("📊 API Platform Analytics")
    st.caption("Platform health monitoring • Anomaly detection • Request pattern analysis")

    health_df, anomaly_df, metrics_df = load_data()

    if health_df.empty and metrics_df.empty:
        st.warning(
            "No data found. Run the pipeline first:\n\n"
            "```bash\npython scripts/generate_sample_data.py\n"
            "python scripts/run_full_pipeline.py\n```"
        )
        return

    # Sidebar filters
    st.sidebar.header("Filters")
    if not health_df.empty:
        endpoints = ["All"] + sorted(health_df["endpoint"].unique().tolist())
        devices = ["All"] + sorted(health_df["device_type"].unique().tolist())
        ep_filter = st.sidebar.selectbox("Endpoint", endpoints)
        dev_filter = st.sidebar.selectbox("Device Type", devices)
    else:
        ep_filter = dev_filter = "All"

    # Overview metrics
    st.header("Overview")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total = health_df["total_requests"].sum() if not health_df.empty else 0
        st.metric("Total Requests", f"{total:,.0f}")
    with col2:
        avg_lat = health_df["avg_latency_ms"].mean() if not health_df.empty else 0
        st.metric("Avg Latency (ms)", f"{avg_lat:.0f}")
    with col3:
        err_rate = health_df["avg_error_rate_pct"].mean() if not health_df.empty else 0
        st.metric("Avg Error Rate %", f"{err_rate:.2f}%")
    with col4:
        n_anom = len(anomaly_df) if not anomaly_df.empty else 0
        st.metric("Anomalies Detected", n_anom)

    # Health status breakdown
    if not health_df.empty:
        st.subheader("Health Status by Endpoint & Device")
        h = health_df.copy()
        if ep_filter != "All":
            h = h[h["endpoint"] == ep_filter]
        if dev_filter != "All":
            h = h[h["device_type"] == dev_filter]

        fig_health = px.bar(
            h,
            x="endpoint",
            y="total_requests",
            color="health_status",
            barmode="stack",
            facet_col="device_type",
            color_discrete_map={"healthy": "#2ecc71", "warning": "#f39c12", "critical": "#e74c3c"},
        )
        fig_health.update_layout(height=400)
        st.plotly_chart(fig_health, width="stretch")

    # Request volume over time
    if not metrics_df.empty:
        st.subheader("Request Volume Over Time")
        m = metrics_df.copy()
        m["metric_hour"] = pd.to_datetime(m["metric_hour"])
        if ep_filter != "All":
            m = m[m["endpoint"] == ep_filter]
        if dev_filter != "All":
            m = m[m["device_type"] == dev_filter]

        vol = m.groupby("metric_hour")["request_count"].sum().reset_index()
        fig_vol = px.line(vol, x="metric_hour", y="request_count", markers=True)
        fig_vol.update_layout(xaxis_title="Hour", yaxis_title="Requests")
        st.plotly_chart(fig_vol, width="stretch")

    # Anomaly explorer
    st.header("Anomaly Explorer")
    if anomaly_df.empty:
        st.info("No anomalies detected in the current dataset.")
    else:
        a = anomaly_df.copy()
        if ep_filter != "All":
            a = a[a["endpoint"] == ep_filter]
        if dev_filter != "All":
            a = a[a["device_type"] == dev_filter]

        st.dataframe(
            a[["metric_hour", "endpoint", "device_type", "metric_type", "observed_value", "expected_value", "z_score", "anomaly_severity"]],
            width="stretch",
        )

        fig_anom = px.scatter(
            a,
            x="metric_hour",
            y="z_score",
            color="metric_type",
            size="z_score",
            hover_data=["endpoint", "device_type", "observed_value"],
        )
        st.plotly_chart(fig_anom, width="stretch")

    st.sidebar.markdown("---")
    st.sidebar.markdown("*API Platform Analytics*")


if __name__ == "__main__":
    main()

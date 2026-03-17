-- Intermediate model: int_request_metrics
-- Aggregates request metrics by hour, endpoint, and device type
-- Enables time-series analysis and anomaly detection

SELECT
    DATE_TRUNC('hour', request_timestamp) AS metric_hour,
    endpoint,
    device_type,
    COUNT(*) AS request_count,
    AVG(latency_ms) AS avg_latency_ms,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY latency_ms) AS p50_latency_ms,
    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY latency_ms) AS p95_latency_ms,
    SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) AS error_count,
    SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS error_rate_pct
FROM staging.stg_api_requests
GROUP BY 1, 2, 3

-- Mart model: fct_daily_health
-- Daily health metrics for stakeholder dashboards
-- Primary table for executive and operational views

SELECT
    DATE(metric_hour) AS report_date,
    endpoint,
    device_type,
    SUM(request_count) AS total_requests,
    AVG(avg_latency_ms) AS avg_latency_ms,
    AVG(p95_latency_ms) AS p95_latency_ms,
    SUM(error_count) AS total_errors,
    AVG(error_rate_pct) AS avg_error_rate_pct,
    CASE
        WHEN AVG(error_rate_pct) > 5 THEN 'critical'
        WHEN AVG(error_rate_pct) > 1 THEN 'warning'
        ELSE 'healthy'
    END AS health_status
FROM intermediate.int_request_metrics
GROUP BY 1, 2, 3

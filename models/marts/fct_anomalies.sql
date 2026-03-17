-- Mart model: fct_anomalies
-- Detected anomalies for alerting and investigation
-- Feeds anomaly explorer dashboard

SELECT
    metric_hour,
    endpoint,
    device_type,
    metric_type,
    observed_value,
    expected_value,
    z_score,
    anomaly_severity,
    detected_at
FROM intermediate.int_anomalies
WHERE anomaly_severity IN ('high', 'critical')
ORDER BY metric_hour DESC, z_score DESC

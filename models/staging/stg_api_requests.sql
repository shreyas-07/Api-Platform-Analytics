-- Staging model: stg_api_requests
-- Cleans and types raw API request data
-- Source: raw.api_requests

SELECT
    request_id,
    CAST(timestamp AS DATETIME) AS request_timestamp,
    endpoint,
    device_type,
    CAST(status_code AS INTEGER) AS status_code,
    CAST(latency_ms AS REAL) AS latency_ms,
    CAST(token_count AS INTEGER) AS token_count,
    user_id,
    region
FROM raw.api_requests
WHERE timestamp IS NOT NULL
  AND endpoint IS NOT NULL
  AND status_code BETWEEN 100 AND 599


-- Silver layer data quality audit

-- 1. Overall record count
SELECT COUNT(*) AS total_records
FROM silver_measurements;


-- 2. NULL checks
SELECT
    COUNT(*) FILTER (WHERE sensor_id IS NULL) AS null_sensor_id,
    COUNT(*) FILTER (WHERE parameter_id IS NULL) AS null_parameter_id,
    COUNT(*) FILTER (WHERE parameter IS NULL) AS null_parameter,
    COUNT(*) FILTER (WHERE unit IS NULL) AS null_unit,
    COUNT(*) FILTER (WHERE value IS NULL) AS null_value,
    COUNT(*) FILTER (WHERE datetime_from IS NULL) AS null_datetime_from,
    COUNT(*) FILTER (WHERE datetime_to IS NULL) AS null_datetime_to
FROM silver_measurements;


-- 3. Duplicate candidate business keys
SELECT
    sensor_id,
    parameter_id,
    datetime_from,
    COUNT(*) AS duplicate_count
FROM silver_measurements
GROUP BY
    sensor_id,
    parameter_id,
    datetime_from
HAVING COUNT(*) > 1
ORDER BY duplicate_count DESC;


-- 4. Parameter and unit distribution
SELECT
    parameter,
    unit,
    COUNT(*) AS record_count
FROM silver_measurements
GROUP BY parameter, unit
ORDER BY parameter, unit;


-- 5. Measurement value profile
SELECT
    MIN(value) AS minimum_value,
    MAX(value) AS maximum_value,
    AVG(value) AS average_value,
    COUNT(*) FILTER (WHERE value < 0) AS negative_values
FROM silver_measurements;


-- 6. Timestamp consistency
SELECT
    COUNT(*) FILTER (
        WHERE datetime_from >= datetime_to
    ) AS invalid_time_intervals
FROM silver_measurements;


-- 7. Flagged records
SELECT
    COUNT(*) FILTER (
        WHERE has_flags = true
    ) AS flagged_records,
    COUNT(*) FILTER (
        WHERE has_flags IS NULL
    ) AS null_flag_status
FROM silver_measurements;

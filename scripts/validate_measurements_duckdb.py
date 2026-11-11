
import duckdb

# Exact successful 30-day ingestion folder
data_path = (
    "data/raw/measurements/sensor_id=12234789/"
    "window=2025-11-11_to_2025-12-11/"
    "run_id=20261111T071815992648Z/page_*.json"
)

con = duckdb.connect()

# Each JSON file contains a results array.
# UNNEST converts each array element into an individual row.
query = f"""
WITH measurements AS (
    SELECT
        m.value AS measurement_value,
        m.parameter.name AS parameter_name,
        m.parameter.units AS parameter_unit,
        m.period.datetimeFrom.utc AS datetime_from,
        m.period.datetimeTo.utc AS datetime_to,
        m.coverage.percentComplete AS coverage_percent,
        m.flagInfo.hasFlags AS has_flags
    FROM read_json_auto('{data_path}') AS p,
         UNNEST(p.results) AS u(m)
)

SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE measurement_value IS NULL
    ) AS null_values,

    COUNT(DISTINCT datetime_from) AS distinct_timestamps,

    COUNT(*) - COUNT(DISTINCT datetime_from)
        AS duplicate_timestamps,

    MIN(datetime_from) AS earliest_measurement,

    MAX(datetime_to) AS latest_measurement,

    COUNT(DISTINCT parameter_name) AS parameter_count,

    COUNT(DISTINCT parameter_unit) AS unit_count,

    COUNT(*) FILTER (
        WHERE has_flags = true
    ) AS flagged_records

FROM measurements;
"""

result = con.execute(query).fetchone()

columns = [item[0] for item in con.description]

print("\nDUCKDB VALIDATION SUMMARY")
print("=" * 45)

for column, value in zip(columns, result):
    print(f"{column}: {value}")

con.close()

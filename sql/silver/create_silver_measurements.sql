
-- Purpose:
-- Transform raw OpenAQ JSON measurements into a structured Silver table.
-- Source: Successful measurement ingestion windows.
-- Output: silver_measurements

CREATE OR REPLACE TABLE silver_measurements AS

WITH raw_measurements AS (

    SELECT
        -- Sensor ID is extracted from the source file path.
        CAST(
            REGEXP_EXTRACT(
                filename,
                'sensor_id=(\d+)',
                1
            ) AS BIGINT
        ) AS sensor_id,

        m.parameter.id AS parameter_id,
        m.parameter.name AS parameter,
        m.parameter.units AS unit,

        m.value AS value,

        m.period.datetimeFrom.utc AS datetime_from,
        m.period.datetimeTo.utc AS datetime_to,

        m.flagInfo.hasFlags AS has_flags,

        m.coverage.percentComplete AS coverage_percent

    FROM read_json_auto(
        $data_paths,
        filename = true
    ) AS p,

    UNNEST(p.results) AS u(m)

)

SELECT
    sensor_id,
    parameter_id,
    parameter,
    unit,
    value,
    datetime_from,
    datetime_to,
    has_flags,
    coverage_percent

FROM raw_measurements;


/* Is SQL mein kya ho raha hai?
Operation	Purpose
read_json_auto()	Raw JSON files read karta hai
filename = true	Source filename ko output mein expose karta hai
REGEXP_EXTRACT()	File path se sensor ID nikalta hai
UNNEST()	Nested measurements ko rows mein convert karta hai
CREATE OR REPLACE TABLE	Silver table create/rebuild karta hai */
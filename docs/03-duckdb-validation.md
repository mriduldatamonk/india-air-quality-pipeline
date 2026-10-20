03 — DuckDB Raw Data Validation
 
Objective
 
Validate the raw JSON data ingested from OpenAQ using SQL, without uploading it to BigQuery.
 
DuckDB is used as a lightweight local validation tool.
 
1. Start Python
 
Open PowerShell in the project root with ".venv" activated.
 
python
 
Import DuckDB and create an in-memory connection:
 
import duckdb
 
con = duckdb.connect()
 
No separate DuckDB server is required.
 
2. Read the Raw JSON File
 
con.sql("""
    select count(*) as total_records
    from read_json_auto('data/raw/india_locations.json')
""").show()
 
Verified output:
 
total_records
-------------
1
 
Why did the count return 1?
 
The JSON file contains one top-level object with two main keys:
 
- "meta": response metadata
- "results": an array of location objects
 
DuckDB reads the outer JSON object as one row.
 
Therefore, "count(*)" returns 1, not the number of locations.
 
3. Expand the Results Array
 
con.sql("""
    select count(*) as total_locations
    from read_json_auto('data/raw/india_locations.json'),
    unnest(results) as t(location)
""").show()
 
Verified result:
 
total_locations
---------------
100
 
How UNNEST works
 
"results" is an array containing location objects.
 
"unnest(results)" expands that array into individual SQL rows.
 
This is similar to "UNNEST()" in Google BigQuery.
 
The alias "t(location)" names the expanded relation and its column.
 
4. Inspect Individual Locations
 
con.sql("""
    select
        location.id as location_id,
        location.name as location_name
    from read_json_auto('data/raw/india_locations.json'),
    unnest(results) as t(location)
    limit 10
""").show()
 
This query displays location IDs and names from the raw JSON.
 
5. Validation Summary
 
Check| Result
Raw JSON file created| Passed
DuckDB can read JSON| Passed
Outer JSON object count| 1
Location records after UNNEST| 100
Full pagination validated| Not yet
Air-quality measurements validated| Not yet
 
6. Important Lessons
 
- A JSON document may contain nested dictionaries and arrays.
- Counting top-level JSON objects is not the same as counting nested records.
- "UNNEST" converts array elements into rows for SQL analysis.
- DuckDB can query JSON directly without a database server.
- Local validation is useful before uploading data to cloud storage.
 
7. Exit Python
 
exit()
 
Next Stage
 
Upload the validated raw JSON file to a Google Cloud Storage bucket.
 
Planned flow:
 
OpenAQ API
    |
    v
Python Ingestion
    |
    v
Local Raw JSON
    |
    +----> DuckDB Validation
    |
    v
Google Cloud Storage
    |
    v
BigQuery Bronze
 
DuckDB is a validation tool, not a mandatory intermediate storage layer.
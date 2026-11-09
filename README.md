India Air Quality Data Pipeline
 
Project Overview
 
A hands-on Data Engineering project to ingest air-quality data from the OpenAQ API, land raw JSON data, validate it using DuckDB, and eventually build a cloud pipeline using Google Cloud Storage, BigQuery, and dbt.
 
Planned Architecture
 
OpenAQ REST API
       |
       v
Python (requests + python-dotenv)
       |
       v
Local Raw JSON Landing
       |
       +----> DuckDB (Local Data Validation)
       |
       v
Google Cloud Storage (Planned)
       |
       v
BigQuery Bronze Layer (Planned)
       |
       v
dbt Silver / Gold Models (Planned)
 
## Current Progress

### Completed

- [x] Python virtual environment setup
- [x] Git repository and GitHub integration
- [x] OpenAQ API authentication
- [x] Initial India location metadata retrieval (100 locations)
- [x] Raw JSON landing (`data/raw/india_locations.json`)
- [x] DuckDB validation of 100 fetched locations
- [x] Initial location and sensor metadata profiling (1,058 sensors across 100 locations)
- [x] Parameter distribution analysis across 12 measurement parameters
- [x] Profiling documentation

### In Progress / Pending

- [ ] Complete India location discovery using API pagination
- [ ] Complete India sensor inventory
- [ ] Sensor-level measurement availability assessment
- [ ] Historical raw measurement ingestion
- [ ] API pagination, retries and rate-limit handling
- [ ] Incremental ingestion and watermark management
- [ ] Raw JSON / Parquet data lake implementation
- [ ] DuckDB data quality validation
- [ ] Google Cloud Storage integration
- [ ] BigQuery Bronze layer ingestion
- [ ] dbt Silver / Gold transformations
- [ ] Scheduling and orchestration
- [ ] GitHub Actions CI/CD
 
Local Setup
 
Create a virtual environment:
 
python -m venv .venv
 
Activate it in PowerShell:
 
.\.venv\Scripts\Activate.ps1
 
Install dependencies:
 
pip install requests python-dotenv duckdb pyarrow
 
Create a ".env" file in the project root:
 
OPENAQ_API_KEY=your_api_key_here
 
Never commit the actual ".env" file or API key.
 
Run API Ingestion
 
python test_openaq.py
 
The script currently fetches one page of India location metadata and writes the API response to a local JSON file.
 
Data Validation
 
DuckDB can query the JSON file directly:
 
import duckdb
 
con = duckdb.connect()
 
con.sql("""
    select count(*) as total_locations
    from read_json_auto('data/raw/india_locations.json'),
    unnest(results) as t(location)
""").show()
 
Verified result: 100 locations in the fetched page.
 
Security
 
The following files are excluded from Git:
 
- ".env" — API credentials
- ".venv/" — Python virtual environment
- "data/raw/" — locally ingested data
- "*.parquet" — local Parquet datasets
- "*.duckdb" — local DuckDB databases
 
Project Status
 
Stage 1: Local API ingestion and validation completed for one page of location metadata.
 
Next: Document the ingestion process, add pagination, and integrate Google Cloud Storage.
 
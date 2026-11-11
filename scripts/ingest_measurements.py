
"""
PURPOSE
-------
Ingest historical measurements from OpenAQ for one pilot sensor.

PIPELINE
--------
1. Read API key from .env
2. Define a rolling 365-day UTC window
3. Fetch all available API pages
4. Save each original API response as raw JSON
5. Write a manifest on both success and failure

PILOT
-----
Sensor: 12234789
Parameter: SO2
Storage: Local JSON
Page size: 1000
"""

import os
import json
from pathlib import Path
from datetime import datetime, timedelta, timezone

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from dotenv import load_dotenv


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError(
        "OPENAQ_API_KEY is missing. Check your .env file."
    )

sensor_id = 12234789
parameter = "so2"
limit = 1000

# Capture current UTC time once so the date window is consistent.
run_time = datetime.now(timezone.utc)

datetime_to = run_time
datetime_from = run_time - timedelta(days=365)

date_from = datetime_from.isoformat(
    timespec="seconds"
).replace("+00:00", "Z")

date_to = datetime_to.isoformat(
    timespec="seconds"
).replace("+00:00", "Z")

# Microseconds reduce the possibility of run-folder collisions.
run_timestamp = run_time.strftime("%Y%m%dT%H%M%S%fZ")


# --------------------------------------------------
# 2. OUTPUT DIRECTORY
# --------------------------------------------------

output_dir = (
    Path("data/raw/measurements")
    / f"sensor_id={sensor_id}"
    / f"run_id={run_timestamp}"
)

output_dir.mkdir(parents=True, exist_ok=False)


# --------------------------------------------------
# 3. API AND RETRY CONFIGURATION
# --------------------------------------------------

url = (
    f"https://api.openaq.org/v3/sensors/"
    f"{sensor_id}/measurements"
)

headers = {
    "X-API-Key": api_key
}

retry_strategy = Retry(
    total=5,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=frozenset(["GET"]),
    respect_retry_after_header=True
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session = requests.Session()
session.mount("https://", adapter)


# --------------------------------------------------
# 4. INGESTION TRACKING
# --------------------------------------------------

page = 1
total_records = 0
pages_fetched = 0
api_found = None

status = "failed"
error_message = None


# --------------------------------------------------
# 5. PAGINATED INGESTION
# --------------------------------------------------

try:

    while True:

        params = {
            "datetime_from": date_from,
            "datetime_to": date_to,
            "limit": limit,
            "page": page
        }

        print(f"Fetching page {page}...")

        response = session.get(
            url,
            headers=headers,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Unexpected API response format.")

        measurements = data.get("results")

        if not isinstance(measurements, list):
            raise ValueError(
                "API response does not contain a valid results list."
            )

        meta = data.get("meta", {})

        if not isinstance(meta, dict):
            raise ValueError("Unexpected API metadata format.")

        if api_found is None:
            api_found = meta.get("found")

        records_on_page = len(measurements)

        # Empty page means there are no more records to ingest.
        if records_on_page == 0:
            print("No more records available.")
            break

        page_file = output_dir / f"page_{page:04d}.json"

        # Preserve the complete original API response.
        with page_file.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=2,
                ensure_ascii=False
            )

        total_records += records_on_page
        pages_fetched += 1

        print(f"Records on page: {records_on_page}")
        print(f"Running total: {total_records}")

        # If API provides an exact integer count, use it as
        # an additional stopping condition.
        if isinstance(api_found, int) and total_records >= api_found:
            print("API-reported record count reached.")
            break

        page += 1

    status = "success"


except Exception as error:

    error_message = f"{type(error).__name__}: {error}"

    print("\nINGESTION FAILED")
    print(error_message)


finally:

    # Always close the HTTP session.
    session.close()

    # Reconcile only when OpenAQ gives an exact integer count.
    count_matches = None

    if isinstance(api_found, int):
        count_matches = (total_records == api_found)

    # Write a manifest whether ingestion succeeds or fails.
    manifest = {
        "sensor_id": sensor_id,
        "parameter": parameter,
        "datetime_from": date_from,
        "datetime_to": date_to,
        "api_found": api_found,
        "total_records_ingested": total_records,
        "pages_fetched": pages_fetched,
        "count_matches_api": count_matches,
        "status": status,
        "error": error_message,
        "ingested_at": run_timestamp
    }

    manifest_file = output_dir / "manifest.json"

    with manifest_file.open("w", encoding="utf-8") as file:
        json.dump(
            manifest,
            file,
            indent=2,
            ensure_ascii=False
        )


# --------------------------------------------------
# 6. FINAL SUMMARY
# --------------------------------------------------

print("\nINGESTION SUMMARY")
print("=" * 50)
print("Status:", status)
print("Sensor ID:", sensor_id)
print("Parameter:", parameter)
print("Records ingested:", total_records)
print("Pages fetched:", pages_fetched)
print("API reported found:", api_found)
print("Count matches API:", count_matches)
print("Output directory:", output_dir)

if status == "failed":
    raise RuntimeError(
        "Ingestion did not complete. Check the error above and manifest."
    )

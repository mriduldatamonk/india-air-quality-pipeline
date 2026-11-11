
"""
30-DAY OPENAQ MEASUREMENT INGESTION PILOT

Fetches all pages for one fixed 30-day window.
Preserves each original API response as JSON.
Writes a manifest for success or failure.
"""

import os
import json
from pathlib import Path
from datetime import datetime, timezone

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from dotenv import load_dotenv


# 1. Configuration

load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError("OPENAQ_API_KEY is missing from .env")

sensor_id = 12234789
parameter = "so2"
limit = 1000

# Fixed window: first 30 days of the original extraction
date_from = "2025-11-11T06:53:33Z"
date_to = "2025-12-11T06:53:33Z"

run_timestamp = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%S%fZ"
)


# 2. Output directory

output_dir = (
    Path("data/raw/measurements")
    / f"sensor_id={sensor_id}"
    / f"window=2025-11-11_to_2025-12-11"
    / f"run_id={run_timestamp}"
)

output_dir.mkdir(parents=True, exist_ok=False)


# 3. API and retry configuration

url = (
    f"https://api.openaq.org/v3/sensors/"
    f"{sensor_id}/measurements"
)

headers = {"X-API-Key": api_key}

retry_strategy = Retry(
    total=5,
    connect=5,
    read=5,
    status=5,
    backoff_factor=2,
    status_forcelist=[408, 429, 500, 502, 503, 504],
    allowed_methods=frozenset(["GET"]),
    respect_retry_after_header=True
)

session = requests.Session()
session.mount(
    "https://",
    HTTPAdapter(max_retries=retry_strategy)
)


# 4. Ingestion tracking

page = 1
total_records = 0
pages_fetched = 0
api_found = None

status = "failed"
error_message = None


# 5. Fetch all pages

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
            timeout=(15, 60)
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Unexpected API response format.")

        measurements = data.get("results")
        meta = data.get("meta", {})

        if not isinstance(measurements, list):
            raise ValueError("Invalid API results list.")

        if not isinstance(meta, dict):
            raise ValueError("Invalid API metadata.")

        if api_found is None:
            api_found = meta.get("found")

        records_on_page = len(measurements)

        if records_on_page == 0:
            print("No more records available.")
            break

        page_file = output_dir / f"page_{page:04d}.json"

        with page_file.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=2,
                ensure_ascii=False
            )

        total_records += records_on_page
        pages_fetched += 1

        print("Records on page:", records_on_page)
        print("Running total:", total_records)

        if isinstance(api_found, int) and total_records >= api_found:
            print("API-reported record count reached.")
            break

        page += 1

    status = "success"


except Exception as error:

    error_message = f"{type(error).__name__}: {error}"
    print("\nINGESTION FAILED:", error_message)


finally:

    session.close()

    manifest = {
        "sensor_id": sensor_id,
        "parameter": parameter,
        "datetime_from": date_from,
        "datetime_to": date_to,
        "api_found": api_found,
        "total_records_ingested": total_records,
        "pages_fetched": pages_fetched,
        "status": status,
        "error": error_message,
        "ingested_at": run_timestamp
    }

    with (output_dir / "manifest.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(manifest, file, indent=2, ensure_ascii=False)


# 6. Summary

print("\n30-DAY WINDOW SUMMARY")
print("=" * 45)
print("Status:", status)
print("Records:", total_records)
print("Pages:", pages_fetched)
print("API found:", api_found)
print("Output:", output_dir)

if status == "failed":
    raise RuntimeError("Window ingestion failed. Check manifest.")

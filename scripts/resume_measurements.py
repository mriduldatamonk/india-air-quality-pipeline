
"""
RESUME OPENAQ MEASUREMENT INGESTION
-----------------------------------
Resumes an incomplete run without downloading saved pages again.

Uses the original run's manifest and date range.
"""

import json
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from dotenv import load_dotenv
import os


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError("OPENAQ_API_KEY is missing from .env")

sensor_id = 12234789
parameter = "so2"
limit = 1000

run_dir = Path(
    "data/raw/measurements/sensor_id=12234789/"
    "run_id=20261111T065333482158Z"
)

manifest_file = run_dir / "manifest.json"

if not manifest_file.exists():
    raise FileNotFoundError("Existing manifest not found.")

with manifest_file.open("r", encoding="utf-8") as file:
    manifest = json.load(file)

if manifest.get("status") == "success":
    raise ValueError("This run is already marked successful.")

if manifest.get("sensor_id") != sensor_id:
    raise ValueError("Sensor ID does not match the recovery configuration.")


# --------------------------------------------------
# 2. VERIFY EXISTING PAGES
# --------------------------------------------------

page_files = sorted(run_dir.glob("page_*.json"))

existing_records = 0
expected_page = 1

for page_file in page_files:

    page_number = int(
        page_file.stem.split("_")[1]
    )

    if page_number != expected_page:
        raise ValueError(
            f"Page sequence broken. Expected page {expected_page}, "
            f"found page {page_number}."
        )

    with page_file.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    saved_results = saved_data.get("results")

    if not isinstance(saved_results, list):
        raise ValueError(
            f"Invalid results list in {page_file.name}"
        )

    existing_records += len(saved_results)
    expected_page += 1

next_page = expected_page

# Reconcile the files against the previous manifest.
manifest_records = manifest.get("total_records_ingested")
manifest_pages = manifest.get("pages_fetched")

if manifest_records != existing_records:
    raise ValueError(
        f"Manifest says {manifest_records} records, "
        f"but JSON files contain {existing_records}."
    )

if manifest_pages != len(page_files):
    raise ValueError(
        f"Manifest says {manifest_pages} pages, "
        f"but found {len(page_files)}."
    )


print("EXISTING DATA VERIFIED")
print("Existing pages:", len(page_files))
print("Existing records:", existing_records)
print("Next page:", next_page)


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
    connect=5,
    read=5,
    status=5,
    backoff_factor=2,
    status_forcelist=[408, 429, 500, 502, 503, 504],
    allowed_methods=frozenset(["GET"]),
    respect_retry_after_header=True
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session = requests.Session()
session.mount("https://", adapter)


# --------------------------------------------------
# 4. RESUME INGESTION
# --------------------------------------------------

total_records = existing_records
pages_fetched = len(page_files)
page = next_page

status = "failed"
error_message = None
api_found = manifest.get("api_found")

# Restore the original date range. Do not calculate a new one.
date_from = manifest["datetime_from"]
date_to = manifest["datetime_to"]

manifest["status"] = "running"
manifest["error"] = None

with manifest_file.open("w", encoding="utf-8") as file:
    json.dump(manifest, file, indent=2, ensure_ascii=False)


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

        if not isinstance(measurements, list):
            raise ValueError("Invalid API results list.")

        meta = data.get("meta", {})

        if not isinstance(meta, dict):
            raise ValueError("Invalid API metadata.")

        if api_found is None:
            api_found = meta.get("found")

        records_on_page = len(measurements)

        if records_on_page == 0:
            print("No more records available.")
            break

        page_file = run_dir / f"page_{page:04d}.json"

        # Never overwrite an existing page.
        if page_file.exists():
            raise FileExistsError(
                f"Refusing to overwrite {page_file.name}"
            )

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

    print("\nRESUME FAILED")
    print(error_message)


finally:

    session.close()

    count_matches = None

    if isinstance(api_found, int):
        count_matches = (total_records == api_found)

    manifest.update({
        "api_found": api_found,
        "total_records_ingested": total_records,
        "pages_fetched": pages_fetched,
        "count_matches_api": count_matches,
        "status": status,
        "error": error_message
    })

    with manifest_file.open("w", encoding="utf-8") as file:
        json.dump(
            manifest,
            file,
            indent=2,
            ensure_ascii=False
        )


# --------------------------------------------------
# 5. SUMMARY
# --------------------------------------------------

print("\nRESUME SUMMARY")
print("=" * 50)
print("Status:", status)
print("Total records:", total_records)
print("Total pages:", pages_fetched)
print("API reported found:", api_found)
print("Output directory:", run_dir)

if status == "failed":
    raise RuntimeError("Resume was unsuccessful. Check the manifest.")

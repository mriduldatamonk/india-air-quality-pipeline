
"""
PARTITIONED OPENAQ MEASUREMENT INGESTION

Extracts a fixed 365-day period in consecutive 30-day windows.

Each window has:
- Its own raw JSON page files
- Its own manifest
- A unique run_id

Features:
- Skips previously completed and verified windows.
- Preserves failed extraction attempts.
- Processes only one pending window per execution.
- Uses HTTP retries for temporary API failures.
- Validates saved page files before marking a window complete.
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
    raise ValueError("OPENAQ_API_KEY is missing from .env")

sensor_id = 12234789
parameter = "so2"

limit = 1000
window_days = 30

# Process only one pending window per execution.
max_windows_per_run = 1
processed_windows = 0

# Original extraction's exact date range.
overall_start = datetime.fromisoformat(
    "2025-11-11T06:53:33+00:00"
)

overall_end = datetime.fromisoformat(
    "2026-11-11T06:53:33+00:00"
)

base_dir = (
    Path("data/raw/measurements")
    / f"sensor_id={sensor_id}"
)


# --------------------------------------------------
# 2. API CONFIGURATION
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
    status_forcelist=[
        408, 429, 500, 502, 503, 504
    ],
    allowed_methods=frozenset(["GET"]),
    respect_retry_after_header=True
)


# --------------------------------------------------
# 3. GENERATE DATE WINDOWS
# --------------------------------------------------

windows = []

window_start = overall_start

while window_start < overall_end:

    window_end = min(
        window_start + timedelta(days=window_days),
        overall_end
    )

    windows.append(
        (window_start, window_end)
    )

    window_start = window_end

print("TOTAL WINDOWS:", len(windows))


# --------------------------------------------------
# 4. VERIFY A PREVIOUSLY COMPLETED WINDOW
# --------------------------------------------------

def verify_completed_window(
    manifest_path,
    expected_start,
    expected_end
):
    """
    Verify that a previous successful run has:
    - Matching date boundaries
    - Matching sensor and parameter
    - All expected page files
    - Valid JSON page structures
    - Matching total record count
    """

    try:

        with manifest_path.open(
            "r",
            encoding="utf-8"
        ) as file:
            manifest = json.load(file)

        if manifest.get("status") != "success":
            return False

        if manifest.get("sensor_id") != sensor_id:
            return False

        if manifest.get("parameter") != parameter:
            return False

        if manifest.get("datetime_from") != expected_start:
            return False

        if manifest.get("datetime_to") != expected_end:
            return False

        expected_pages = manifest.get("pages_fetched")
        expected_records = manifest.get(
            "total_records_ingested"
        )

        if not isinstance(expected_pages, int):
            return False

        if not isinstance(expected_records, int):
            return False

        run_dir = manifest_path.parent

        page_files = sorted(
            run_dir.glob("page_*.json")
        )

        if len(page_files) != expected_pages:
            return False

        actual_records = 0

        for page_number, page_file in enumerate(
            page_files,
            start=1
        ):

            expected_filename = (
                f"page_{page_number:04d}.json"
            )

            if page_file.name != expected_filename:
                return False

            with page_file.open(
                "r",
                encoding="utf-8"
            ) as file:
                page_data = json.load(file)

            if not isinstance(page_data, dict):
                return False

            results = page_data.get("results")

            if not isinstance(results, list):
                return False

            if len(results) == 0:
                return False

            actual_records += len(results)

        if actual_records != expected_records:
            return False

        return True

    except (
        OSError,
        ValueError,
        TypeError,
        json.JSONDecodeError
    ):
        return False


# --------------------------------------------------
# 5. PROCESS DATE WINDOWS
# --------------------------------------------------

for index, (start, end) in enumerate(
    windows,
    start=1
):

    start_api = start.isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")

    end_api = end.isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")

    window_label = (
        f"{start.strftime('%Y-%m-%d')}_to_"
        f"{end.strftime('%Y-%m-%d')}"
    )

    window_dir = (
        base_dir / f"window={window_label}"
    )

    # ----------------------------------------------
    # 5A. CHECK PREVIOUS RUNS
    # ----------------------------------------------

    already_complete = False

    if window_dir.exists():

        previous_manifests = sorted(
            window_dir.glob("run_id=*/manifest.json")
        )

        for old_manifest in previous_manifests:

            if verify_completed_window(
                old_manifest,
                start_api,
                end_api
            ):

                already_complete = True
                break

    if already_complete:

        print(
            f"\nWINDOW {index}/{len(windows)} "
            "ALREADY COMPLETE — SKIPPING"
        )

        continue

    # ----------------------------------------------
    # 5B. CREATE A NEW RUN
    # ----------------------------------------------

    run_timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%S%fZ")

    output_dir = (
        window_dir / f"run_id={run_timestamp}"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=False
    )

    page = 1
    total_records = 0
    pages_fetched = 0
    api_found = None

    status = "failed"
    error_message = None

    print(
        f"\nWINDOW {index}/{len(windows)}"
    )

    print("FROM:", start_api)
    print("TO:", end_api)

    # ----------------------------------------------
    # 5C. CREATE API SESSION
    # ----------------------------------------------

    session = requests.Session()

    session.mount(
        "https://",
        HTTPAdapter(
            max_retries=retry_strategy
        )
    )

    # ----------------------------------------------
    # 5D. FETCH PAGINATED MEASUREMENTS
    # ----------------------------------------------

    try:

        while True:

            params = {
                "datetime_from": start_api,
                "datetime_to": end_api,
                "limit": limit,
                "page": page
            }

            print(
                f"Fetching page {page}..."
            )

            response = session.get(
                url,
                headers=headers,
                params=params,
                timeout=(15, 60)
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, dict):
                raise ValueError(
                    "Unexpected API response format."
                )

            measurements = data.get("results")
            meta = data.get("meta", {})

            if not isinstance(measurements, list):
                raise ValueError(
                    "Invalid API results list."
                )

            if not isinstance(meta, dict):
                raise ValueError(
                    "Invalid API metadata."
                )

            if api_found is None:
                api_found = meta.get("found")

            records_on_page = len(measurements)

            # Empty page means pagination has ended.
            if records_on_page == 0:

                print(
                    "No more records in this window."
                )

                break

            # Save the original API response.
            page_file = (
                output_dir
                / f"page_{page:04d}.json"
            )

            with page_file.open(
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    data,
                    file,
                    indent=2,
                    ensure_ascii=False
                )

            total_records += records_on_page
            pages_fetched += 1

            print(
                "Records on page:",
                records_on_page
            )

            print(
                "Window total:",
                total_records
            )

            # Stop if API reports an exact integer count.
            if (
                isinstance(api_found, int)
                and not isinstance(api_found, bool)
                and total_records >= api_found
            ):

                break

            page += 1

        status = "success"

    except Exception as error:

        error_message = (
            f"{type(error).__name__}: {error}"
        )

        print(
            "WINDOW FAILED:",
            error_message
        )

    finally:

        session.close()

        # ------------------------------------------
        # 5E. WRITE WINDOW MANIFEST
        # ------------------------------------------

        manifest = {
            "sensor_id": sensor_id,
            "parameter": parameter,
            "window_number": index,
            "datetime_from": start_api,
            "datetime_to": end_api,
            "api_found": api_found,
            "total_records_ingested": total_records,
            "pages_fetched": pages_fetched,
            "status": status,
            "error": error_message,
            "ingested_at": run_timestamp
        }

        manifest_path = (
            output_dir / "manifest.json"
        )

        with manifest_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                manifest,
                file,
                indent=2,
                ensure_ascii=False
            )

    # ----------------------------------------------
    # 5F. WINDOW SUMMARY
    # ----------------------------------------------

    print(
        "WINDOW STATUS:",
        status
    )

    print(
        "WINDOW RECORDS:",
        total_records
    )

    if status == "success":

        processed_windows += 1

    # Stop after a failed window.
    if status == "failed":

        print(
            "Stopping extraction. "
            "Successful windows are preserved."
        )

        break

    # Stop after one successful pending window.
    if processed_windows >= max_windows_per_run:

        print(
            "Maximum windows per execution reached."
        )

        break


# --------------------------------------------------
# 6. FINAL STATUS
# --------------------------------------------------

print(
    "\nPARTITIONED INGESTION PROCESS FINISHED"
)

print(
    "NEW SUCCESSFUL WINDOWS THIS RUN:",
    processed_windows
)

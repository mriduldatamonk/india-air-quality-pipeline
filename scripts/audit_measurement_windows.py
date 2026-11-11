
"""
CONSOLIDATED OPENAQ MEASUREMENT AUDIT

Audits all 13 partitioned measurement windows.

Checks:
- Window manifest status
- Expected vs actual page count
- Expected vs actual record count
- Missing or invalid JSON pages
- Overall records and pages summary

This script is READ-ONLY.
It does not call the API or modify raw data.
"""

import json
from pathlib import Path


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

base_dir = Path(
    "data/raw/measurements/sensor_id=12234789"
)

expected_windows = 13

total_records = 0
total_pages = 0
passed_windows = 0
failed_windows = 0


# --------------------------------------------------
# 2. AUDIT EACH WINDOW
# --------------------------------------------------

print("\nOPENAQ CONSOLIDATED AUDIT")
print("=" * 65)

window_dirs = sorted(
    base_dir.glob("window=*")
)

print("Window directories found:", len(window_dirs))


for window_dir in window_dirs:

    manifests = sorted(
        window_dir.glob("run_id=*/manifest.json")
    )

    # Find a successful run whose files pass validation.
    valid_run = None

    for manifest_path in manifests:

        try:

            with manifest_path.open(
                "r",
                encoding="utf-8"
            ) as file:
                manifest = json.load(file)

            if manifest.get("status") != "success":
                continue

            run_dir = manifest_path.parent

            expected_pages = manifest.get(
                "pages_fetched"
            )

            expected_records = manifest.get(
                "total_records_ingested"
            )

            if not isinstance(expected_pages, int):
                continue

            if not isinstance(expected_records, int):
                continue

            page_files = sorted(
                run_dir.glob("page_*.json")
            )

            if len(page_files) != expected_pages:
                continue

            actual_records = 0
            valid_json = True

            for page_number, page_file in enumerate(
                page_files,
                start=1
            ):

                if page_file.name != (
                    f"page_{page_number:04d}.json"
                ):
                    valid_json = False
                    break

                with page_file.open(
                    "r",
                    encoding="utf-8"
                ) as file:
                    page_data = json.load(file)

                if not isinstance(page_data, dict):
                    valid_json = False
                    break

                results = page_data.get("results")

                if not isinstance(results, list):
                    valid_json = False
                    break

                if len(results) == 0:
                    valid_json = False
                    break

                actual_records += len(results)

            if not valid_json:
                continue

            if actual_records != expected_records:
                continue

            valid_run = {
                "manifest": manifest,
                "pages": len(page_files),
                "records": actual_records,
                "run_id": run_dir.name
            }

            break

        except (
            OSError,
            ValueError,
            TypeError,
            json.JSONDecodeError
        ):
            continue

    # ----------------------------------------------
    # 3. WINDOW RESULT
    # ----------------------------------------------

    print("\n" + "-" * 65)
    print("WINDOW:", window_dir.name)

    if valid_run is None:

        print("VERIFICATION: FAILED")
        print("Reason: No successful, structurally valid run found.")

        failed_windows += 1
        continue

    manifest = valid_run["manifest"]

    print("Run:", valid_run["run_id"])
    print("Status:", manifest.get("status"))
    print("Pages:", valid_run["pages"])
    print("Records:", valid_run["records"])
    print("Date from:", manifest.get("datetime_from"))
    print("Date to:", manifest.get("datetime_to"))
    print("VERIFICATION: PASSED")

    total_pages += valid_run["pages"]
    total_records += valid_run["records"]
    passed_windows += 1


# --------------------------------------------------
# 4. FINAL AUDIT SUMMARY
# --------------------------------------------------

print("\n")
print("=" * 65)
print("FINAL AUDIT SUMMARY")
print("=" * 65)

print("Expected windows:", expected_windows)
print("Discovered windows:", len(window_dirs))
print("Passed windows:", passed_windows)
print("Failed windows:", failed_windows)
print("Total JSON pages:", total_pages)
print("Total measurement records:", total_records)

if (
    len(window_dirs) == expected_windows
    and passed_windows == expected_windows
    and failed_windows == 0
):
    print("\nOVERALL AUDIT: PASSED")

else:
    print("\nOVERALL AUDIT: FAILED")

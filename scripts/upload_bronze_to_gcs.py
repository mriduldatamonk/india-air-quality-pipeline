
"""
============================================================
SCRIPT: upload_bronze_to_gcs.py
PROJECT: India Air Quality Pipeline
============================================================

BHAI, AB TAK KYA KIYA HAI?

OpenAQ API se humne SO2 sensor ka approximately
1 year ka raw measurement data extract kiya hai.

Data abhi local machine ke data/raw/measurements/
folder mein JSON files ke form mein pada hai.

Ab is data ko GCS Bronze layer mein upload karna hai.

LEKIN SEEDHA UPLOAD NAHI KARENGE!

Local folder mein successful, failed aur accidental
partial extraction runs sab pade hain.

Hum sirf verified successful runs ko Bronze mein
bhejna chahte hain.

YE SCRIPT KYA KAREGI?

1. Saare manifest.json files scan karegi.
2. Sirf successful runs select karegi.
3. Manifest aur actual JSON page count compare karegi.
4. Manifest aur actual measurement record count compare karegi.
5. Sensor ID aur page sequence verify karegi.
6. Valid files ke GCS destination paths banayegi.

IMPORTANT:

Default execution:
- DRY RUN mode.
- No files uploaded.
- No local files modified or deleted.

Actual upload:
- Requires explicit --upload argument.
- Uploads only validated successful runs.
- Existing GCS objects are protected from overwrite.

EXPECTED RESULT:
13 successful runs
34 JSON pages
13 manifests
47 total objects

============================================================
"""

import argparse
import json
import re
import subprocess

from pathlib import Path

BUCKET = "india-air-quality-pipeline-bronze-2026"
SOURCE_DIR = Path("data/raw/measurements")


def discover_successful_runs():
    successful_runs = []

    for manifest_path in SOURCE_DIR.rglob("manifest.json"):
        with manifest_path.open("r", encoding="utf-8") as file:
            manifest = json.load(file)

        if manifest.get("status") == "success":
            successful_runs.append(manifest_path.parent)

    return successful_runs


def validate_run(run_dir):
    manifest_path = run_dir / "manifest.json"

    with manifest_path.open("r", encoding="utf-8") as file:
        manifest = json.load(file)

    errors = []

    page_files = sorted(run_dir.glob("page_*.json"))

    # Check 1: Manifest page count vs actual page files
    expected_pages = manifest.get("pages_fetched")

    if expected_pages != len(page_files):
        errors.append(
            f"Page count mismatch: expected {expected_pages}, "
            f"found {len(page_files)}"
        )

    # Check 2: Sensor ID consistency
    match = re.search(r"sensor_id=(\d+)", str(run_dir))

    if not match or int(match.group(1)) != manifest.get("sensor_id"):
        errors.append("Sensor ID mismatch between manifest and folder")

    # Check 3: JSON integrity, page sequence and record count
    actual_records = 0

    for expected_page, page_path in enumerate(page_files, start=1):
        try:
            with page_path.open("r", encoding="utf-8") as file:
                page_data = json.load(file)

            if not isinstance(page_data.get("results"), list):
                errors.append(f"{page_path.name}: results is not a list")
                continue

            if page_data.get("meta", {}).get("page") != expected_page:
                errors.append(
                    f"{page_path.name}: unexpected API page number"
                )

            actual_records += len(page_data["results"])

        except (json.JSONDecodeError, OSError) as error:
            errors.append(f"{page_path.name}: {error}")

    # Check 4: Manifest record count vs actual records
    expected_records = manifest.get("total_records_ingested")

    if expected_records != actual_records:
        errors.append(
            f"Record count mismatch: expected {expected_records}, "
            f"found {actual_records}"
        )

    return errors, page_files


def build_upload_plan():
    runs = discover_successful_runs()
    upload_plan = []
    failed_runs = []

    for run_dir in runs:
        errors, page_files = validate_run(run_dir)

        if errors:
            failed_runs.append((run_dir, errors))
            continue

        manifest_path = run_dir / "manifest.json"

        for local_file in [*page_files, manifest_path]:
            relative_path = local_file.relative_to(SOURCE_DIR)

            destination = (
                f"gs://{BUCKET}/bronze/measurements/"
                f"{relative_path.as_posix()}"
            )

            upload_plan.append((local_file, destination))

    return runs, upload_plan, failed_runs



def upload_files(upload_plan):
    uploaded = 0

    for local_file, destination in upload_plan:
        print(f"Uploading: {local_file}")

        subprocess.run(
            [
                "gcloud",
                "storage",
                "cp",
                "--if-generation-match=0",
                str(local_file),
                destination,
            ],
            check=True,
        )

        uploaded += 1

    return uploaded


def main():
    parser = argparse.ArgumentParser(
        description="Upload validated OpenAQ raw data to GCS Bronze"
    )

    parser.add_argument(
        "--upload",
        action="store_true",
        help="Perform actual GCS upload. Without this flag, only dry-run.",
    )

    args = parser.parse_args()

    runs, upload_plan, failed_runs = build_upload_plan()

    print("BRONZE UPLOAD")
    print("=====================")
    print(f"Successful runs discovered: {len(runs)}")
    print(f"Objects planned: {len(upload_plan)}")

    if failed_runs:
        print("\nVALIDATION FAILED. UPLOAD ABORTED.")

        for run_dir, errors in failed_runs:
            print(f"\n{run_dir}")
            for error in errors:
                print(f"  - {error}")

        raise SystemExit(1)

    if len(upload_plan) != 47:
        print("\nUnexpected object count. Upload aborted.")
        raise SystemExit(1)

    if not args.upload:
        print("\nDRY RUN: VALIDATION PASSED")
        print("No files uploaded.")
        print("Use --upload to perform actual upload.")
        return

    uploaded = upload_files(upload_plan)

    print("\n=====================")
    print(f"Upload completed: {uploaded}/{len(upload_plan)} objects")


if __name__ == "__main__":
    main()


import json
import re
from pathlib import Path

import duckdb


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

MEASUREMENTS_DIR = PROJECT_ROOT / "data/raw/measurements"
DATABASE_PATH = PROJECT_ROOT / "data/processed/air_quality.duckdb"
SQL_PATH = PROJECT_ROOT / "sql/silver/create_silver_measurements.sql"


def discover_successful_runs():
    """Find successful runs and validate their JSON page files."""

    successful_files = []
    expected_total_records = 0

    manifests = sorted(MEASUREMENTS_DIR.rglob("manifest.json"))

    for manifest_path in manifests:

        with open(manifest_path, "r", encoding="utf-8") as file:
            manifest = json.load(file)

        # Ignore failed or incomplete ingestion runs.
        if manifest.get("status") != "success":
            continue

        sensor_id = manifest["sensor_id"]

        # Find JSON pages belonging to this run.
        page_files = sorted(
            manifest_path.parent.glob("page_*.json")
        )

        expected_pages = manifest["pages_fetched"]
        expected_records = manifest["total_records_ingested"]

        if len(page_files) != expected_pages:
            raise ValueError(
                f"Page count mismatch: {manifest_path}"
            )

        actual_records = 0

        for page_path in page_files:

            with open(page_path, "r", encoding="utf-8") as file:
                page_data = json.load(file)

            actual_records += len(page_data.get("results", []))

        if actual_records != expected_records:
            raise ValueError(
                f"Record count mismatch: {manifest_path}. "
                f"Expected={expected_records}, Actual={actual_records}"
            )

        # Verify sensor ID can be recovered from the source path.
        path_sensor_match = re.search(
            r"sensor_id=(\d+)",
            str(manifest_path)
        )

        if not path_sensor_match:
            raise ValueError(
                f"Sensor ID missing from path: {manifest_path}"
            )

        if int(path_sensor_match.group(1)) != sensor_id:
            raise ValueError(
                f"Sensor ID mismatch: {manifest_path}"
            )

        successful_files.extend(
            str(path.resolve()) for path in page_files
        )

        expected_total_records += expected_records

        print(
            f"VALIDATED: sensor={sensor_id}, "
            f"pages={len(page_files)}, "
            f"records={actual_records}"
        )

    if not successful_files:
        raise RuntimeError("No validated successful runs found.")

    return successful_files, expected_total_records


def build_silver():

    page_files, expected_records = discover_successful_runs()

    # Create database directory if it does not exist.
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Read transformation SQL.
    sql_query = SQL_PATH.read_text(encoding="utf-8")

    # Connect to persistent DuckDB database.
    con = duckdb.connect(str(DATABASE_PATH))

    try:
        # Execute SQL using the discovered JSON file paths.
        con.execute(
            sql_query,
            {"data_paths": page_files}
        )

        actual_records = con.execute(
            "SELECT COUNT(*) FROM silver_measurements"
        ).fetchone()[0]

        print("\nSILVER BUILD SUMMARY")
        print("=" * 45)
        print(f"JSON files processed: {len(page_files)}")
        print(f"Expected records: {expected_records}")
        print(f"Silver records: {actual_records}")

        if actual_records != expected_records:
            raise ValueError(
                "Silver record count does not match ingestion manifests."
            )

        print("\nSILVER BUILD: PASSED")

    finally:
        con.close()


if __name__ == "__main__":
    build_silver()



# Is script ka flow
# 1. rglob() recursively saare manifests find karta hai.
# 2. Failed manifests skip hote hain.
# 3. Har successful run ke JSON pages count hote hain.
# 4. JSON ke results arrays se actual records count hote hain.
# 5. Manifest aur actual counts match hone par files SQL ko di jaati hain.
# 6. DuckDB mein silver_measurements table create hoti hai.
# 7. Final record count ingestion manifests ke total se compare hota hai.
# Ek important limitation: abhi hum structural validation aur record-count reconciliation kar rahe hain. Business-key deduplication abhi implement nahi hui hai. Uske liye pehle source uniqueness verify karenge.
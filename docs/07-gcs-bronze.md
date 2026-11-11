
# 07 — Google Cloud Storage Bronze Layer

## 1. Objective

Implement the Bronze layer using Google Cloud Storage (GCS).

The Bronze layer stores original OpenAQ API measurement responses as raw JSON objects before analytical transformation.

## 2. Architecture

```text
OpenAQ REST API
       |
       v
Python Ingestion
       |
       v
Local Raw JSON + Run Manifests
       |
       v
Google Cloud Storage — Bronze
       |
       v
PySpark — Silver (Planned)
       |
       v
BigQuery — Gold (Planned)
```

DuckDB is used for local exploration and validation. It is not a mandatory intermediate production storage layer.

## 3. GCS Bucket Configuration

| Property | Configuration |
|---|---|
| Bucket | india-air-quality-pipeline-bronze-2026 |
| GCP Project | india-air-quality-pipeline |
| Location | us-central1 (Iowa) |
| Storage Class | Standard |
| Public Access | Prevented |
| Soft Delete Retention | 7 days |

Soft delete provides a recovery window for deleted objects. It is not an automatic data-expiration policy.

## 4. Bronze Object Structure

Example:

```text
gs://india-air-quality-pipeline-bronze-2026/
  bronze/
    measurements/
      sensor_id=12234789/
        window=2025-11-11_to_2025-12-11/
          run_id=20261111T071815992648Z/
            page_0001.json
            page_0002.json
            page_0003.json
            manifest.json
```

Naming conventions:

- `sensor_id`: OpenAQ sensor identifier.
- `window`: measurement extraction date range.
- `run_id`: unique ingestion run identifier.
- `page_NNNN.json`: original paginated API response.
- `manifest.json`: ingestion run metadata.

This is logical folder organization in GCS, not database partitioning.

## 5. Upload Implementation

Script: `scripts/upload_bronze_to_gcs.py`

The uploader discovers successful ingestion runs using their manifests.

Before uploading, it validates:

1. Run manifest has successful status.
2. Number of page files matches the manifest.
3. Sensor ID in the folder matches the manifest.
4. Each page contains a valid `results` list.
5. Page sequence metadata is checked.
6. Actual record count matches the manifest.

The relative local folder structure is preserved under the GCS `bronze/measurements/` prefix.

### Dry Run

Run from the repository root:

```bash
python scripts/upload_bronze_to_gcs.py
```

The default behaviour validates eligible runs and displays the upload plan without uploading objects.

### Actual Upload

```bash
python scripts/upload_bronze_to_gcs.py --upload
```

The uploader uses GCS generation preconditions to prevent overwriting existing objects.

Google Cloud CLI must be installed and authenticated in the execution environment.

## 6. Verified Bronze Upload

| Metric | Verified Result |
|---|---:|
| Successful ingestion windows | 13 |
| Measurement JSON page files | 34 |
| Manifest JSON files | 13 |
| Total GCS objects | 47 |
| Measurement records | 25,860 |
| Failed ingestion windows included | 0 |

Coverage period: `2025-11-11` to `2026-11-11`.

The original failed ingestion attempt and accidental partial run were excluded.

### Verification Commands

Count JSON objects:

```bash
gcloud storage ls --recursive gs://india-air-quality-pipeline-bronze-2026/bronze/measurements/ | grep -E '\.json$' | wc -l
```

Count manifests:

```bash
gcloud storage ls --recursive gs://india-air-quality-pipeline-bronze-2026/bronze/measurements/ | grep -E '/manifest\.json$' | wc -l
```

Count measurement pages:

```bash
gcloud storage ls --recursive gs://india-air-quality-pipeline-bronze-2026/bronze/measurements/ | grep -E '/page_[0-9]+\.json$' | wc -l
```

Verified counts:

- JSON objects: 47
- Manifests: 13
- Measurement pages: 34

Recursive listings may also show directory-prefix entries. Therefore, count matching JSON object paths rather than all listing lines.

## 7. Design Decisions

- Bronze stores original API response JSON.
- Ingestion manifests are retained alongside page files.
- Only successful runs are eligible for upload.
- Local raw files are excluded from Git.
- GCS is the Bronze storage layer; BigQuery is not used as Bronze.
- PySpark will read raw JSON objects directly from GCS.

## 8. Current Limitations

- The current upload covers one selected sensor's historical data.
- The uploader discovers successful local ingestion runs.
- This initial upload is a completed batch, not a scheduled process.
- Automated orchestration and monitoring are not implemented.
- Structural validation does not independently prove source API completeness.

## 9. Next Stage — PySpark Silver

The next stage will:

1. Read Bronze JSON objects directly from GCS.
2. Flatten nested measurement response structures.
3. Attach sensor metadata using sensor ID from ingestion context.
4. Enforce schema and data types.
5. Clean and deduplicate measurements.
6. Apply data quality checks.
7. Write transformed Parquet files to GCS Silver.

BigQuery will be used later for Gold analytical tables.

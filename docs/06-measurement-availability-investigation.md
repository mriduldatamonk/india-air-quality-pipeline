# Historical Measurement Availability Investigation

## 1. Objective

Understand why selected sensors return zero historical measurements despite being present in the OpenAQ sensor inventory.

## 2. Existing Evidence

### Sensor Inventory
- Total locations: 775
- Total sensors: 9,706
- Distinct parameters: 15

### Historical Availability Tests

| Sensor ID | Parameter | Last 30 Days | Last 12 Months |
|---|---|---:|---:|
| 23 | PM2.5 | 0 | 0 |
| 13864 | PM2.5 | 0 | 0 |
| 26 | PM10 | 0 | 0 |
| 31 | PM10 | 0 | 0 |
| 13866 | NO2 | 0 | 0 |
| 28 | NO2 | 0 | 0 |
| 27 | CO | 0 | 0 |
| 33 | CO | 0 | 0 |
| 12234789 | SO2 | >100 | >100 |
| 393 | SO2 | 0 | 0 |
| 24 | O3 | 0 | 0 |
| 29 | O3 | 0 | 0 |

## 3. Confirmed Observations

- All 12 sensors exist in the location metadata inventory.
- 11 sensors returned zero records in both tested windows.
- Sensor 12234789 returned more than 100 matching records.
- Extending the date range from 30 to 365 days did not change the observed results.

## 4. Unknowns

- Whether zero-record sensors have older measurements outside the tested period.
- Whether the API filters are behaving as expected.
- Whether sensor metadata and measurement availability differ.
- Whether the selected sample represents the wider Indian sensor inventory.

## 5. Investigation Principles

- Do not classify a sensor as inactive based on a single zero-record response.
- Verify API documentation and response metadata before changing ingestion logic.
- Reuse existing evidence wherever possible.
- Record a hypothesis and expected outcome before each experiment.
- Avoid large-scale ingestion until availability behaviour is understood.

## 6. Next Investigation

Review the official OpenAQ API contract and compare the complete response metadata for one zero-record sensor and one sensor returning measurements.

No new ingestion workload will be initiated until the investigation is complete.
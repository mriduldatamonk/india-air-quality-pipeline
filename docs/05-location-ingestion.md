# India Location Pagination – Initial Test

## Objective
Verify that OpenAQ API v3 supports pagination for retrieving India's location metadata.

## API Configuration
- Endpoint: `GET /v3/locations`
- Country ID: `9` (India)
- Page size: `100`
- Pages tested: 1, 2, 3

## Test Results

| Page | Records returned | First location ID |
|---|---:|---:|
| 1 | 100 | 12 |
| 2 | 100 | 5624 |
| 3 | 100 | 6970 |

## Findings
- API successfully returned 100 records per page.
- Different first location IDs indicate that pagination is progressing.
- The initial dataset contains only the first 100 locations.
- Complete India location discovery requires fetching subsequent pages.

## Next Step
Build a reusable ingestion script that fetches all available location pages and saves the consolidated raw response without overwriting the original dataset.

## Historical Measurement Availability – Initial 30-Day Test

### Objective

Determine whether selected sensors have historical air-quality measurements available through the OpenAQ API.

### Test Configuration

- Endpoint: `/v3/sensors/{sensor_id}/measurements`
- Date range: 10 October 2026 to 9 November 2026
- Duration: 30 days
- Selected sensors: 12
- Page size: 100 records
- Page tested: 1

### Results

| Parameter | Sensor ID | Records Returned | API Found |
|---|---:|---:|---:|
| PM2.5 | 23 | 0 | 0 |
| PM2.5 | 13864 | 0 | 0 |
| PM10 | 26 | 0 | 0 |
| PM10 | 31 | 0 | 0 |
| NO2 | 13866 | 0 | 0 |
| NO2 | 28 | 0 | 0 |
| CO | 27 | 0 | 0 |
| CO | 33 | 0 | 0 |
| SO2 | 12234789 | 100 | >100 |
| SO2 | 393 | 0 | 0 |
| O3 | 24 | 0 | 0 |
| O3 | 29 | 0 | 0 |

### Key Findings

- 11 out of 12 selected sensors returned zero records for the tested date range.
- Sensor 12234789 (SO2) returned 100 records on the first page.
- The API reported `found: >100` for this sensor, indicating more matching records exist.
- The first-page result is not the complete historical dataset.

### Engineering Interpretation

Sensor metadata availability does not guarantee historical measurement availability.

A zero-record response for a 30-day window does not establish that a sensor has never produced measurements. Older historical data may still exist.

### Limitations

- Only 12 sensors were tested.
- Only one 30-day date window was tested.
- Only the first page of results was requested.
- The sample is not geographically representative of India.

### Next Step

Expand the date range to 12 months and repeat the test on the same 12 sensors to compare historical availability across different time windows.



## Historical Measurement Availability – 12-Month Test

### Objective

Determine whether extending the historical date range from 30 days to 12 months changes measurement availability for the selected sensors.

### Test Configuration

- Endpoint: `/v3/sensors/{sensor_id}/measurements`
- Date from: 2025-11-11T04:14:21Z
- Date to: 2026-11-11T04:14:21Z
- Duration: 365 days
- Selected sensors: 12
- Page size: 100
- Page tested: 1

### Results

| Parameter | Sensor ID | Records Returned | API Found |
|---|---:|---:|---:|
| PM2.5 | 23 | 0 | 0 |
| PM2.5 | 13864 | 0 | 0 |
| PM10 | 26 | 0 | 0 |
| PM10 | 31 | 0 | 0 |
| NO2 | 13866 | 0 | 0 |
| NO2 | 28 | 0 | 0 |
| CO | 27 | 0 | 0 |
| CO | 33 | 0 | 0 |
| SO2 | 12234789 | 100 | >100 |
| SO2 | 393 | 0 | 0 |
| O3 | 24 | 0 | 0 |
| O3 | 29 | 0 | 0 |

### Key Findings

- The same 11 sensors returned zero records in both the 30-day and 12-month tests.
- Sensor 12234789 (SO2) returned 100 records in both tests.
- The API reported `found: >100` for sensor 12234789.
- Extending the date range did not change the availability results for this sample.

### Engineering Interpretation

The tested sensors have different observed measurement availability despite being present in the sensor metadata inventory.

The 12-month test does not establish lifetime data availability or permanent sensor inactivity.

### Limitations

- Only 12 sensors were tested.
- Only the first page was requested.
- The sample is not geographically representative.
- The historical availability of the remaining 9,694 sensors is unknown.

### Next Step

Investigate sensor metadata and API response behaviour for zero-record sensors before expanding the measurement ingestion workload.

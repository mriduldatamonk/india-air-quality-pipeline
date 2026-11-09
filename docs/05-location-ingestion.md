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

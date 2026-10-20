02 — OpenAQ API Ingestion
 
Objective
 
Fetch real-world air-quality station metadata from the OpenAQ REST API using Python and land the raw API response as a JSON file.
 
This is the first ingestion stage of the India Air Quality Data Pipeline.
 
1. Authentication
 
OpenAQ API v3 uses an API key supplied in the request header.
 
Store the key in ".env":
 
OPENAQ_API_KEY=your_actual_key
 
Never commit ".env" or share the actual API key.
 
Load it in Python:
 
import os
from dotenv import load_dotenv
 
load_dotenv()
 
api_key = os.getenv("OPENAQ_API_KEY")
 
if not api_key:
    raise ValueError("OPENAQ_API_KEY is missing from .env")
 
headers = {"X-API-Key": api_key}
 
Explanation
 
- "load_dotenv()" loads variables from ".env".
- "os.getenv()" reads the API key.
- The "if" condition stops execution when the key is missing.
- "X-API-Key" passes authentication information in the HTTP request header.
 
2. Explore India Country Metadata
 
Endpoint:
 
GET https://api.openaq.org/v3/countries
 
Python request:
 
response = requests.get(
    "https://api.openaq.org/v3/countries",
    headers=headers,
    timeout=30
)
 
The response contains a top-level JSON object with "meta" and "results".
 
India was identified with:
 
- Country code: "IN"
- Country ID: "9"
 
Troubleshooting: HTTP 422
 
An earlier request used:
 
/v3/countries/IN
 
It returned HTTP 422 because the endpoint expected an integer country ID rather than the string "IN".
 
Lesson: Always verify endpoint path parameters and their data types.
 
3. Retrieve Indian Monitoring Locations
 
Endpoint:
 
GET https://api.openaq.org/v3/locations
 
Working request:
 
response = requests.get(
    "https://api.openaq.org/v3/locations",
    headers=headers,
    params={"countries_id": 9, "limit": 100},
    timeout=30
)
 
Query parameters
 
Parameter| Purpose
"countries_id=9"| Filter locations to India
"limit=100"| Request up to 100 records in this page
"timeout=30"| Stop waiting after 30 seconds
 
The API response contains location metadata, including location IDs, names, coordinates, and sensors.
 
Examples encountered during testing included IIT Kanpur and Delhi monitoring stations.
 
4. Understand JSON Structure
 
Simplified illustrative response:
 
{
  "meta": {
    "found": 2
  },
  "results": [
    {
      "id": 12,
      "name": "Example Location A"
    },
    {
      "id": 13,
      "name": "Example Location B"
    }
  ]
}
 
Python structure:
 
- The complete response is a dictionary.
- "meta" is a key whose value is another dictionary.
- "results" is a key whose value is a list.
- Each element of "results" is a dictionary.
 
Iterating through locations:
 
data = response.json()
 
for location in data.get("results", []):
    print(location.get("id"), location.get("name"))
 
"data.get("results", [])" safely retrieves the list, returning an empty list if the key is missing.
 
5. Explore Nested Sensor Metadata
 
Each location can contain a list of sensors.
 
for location in data.get("results", []):
    print("Location:", location.get("name"))
 
    for sensor in location.get("sensors", []):
        print(
            "Sensor ID:", sensor.get("id"),
            "| Parameter:", sensor.get("parameter", {}).get("name")
        )
 
This is a nested loop:
 
1. The outer loop iterates through locations.
2. The inner loop iterates through sensors belonging to each location.
 
Sensor parameters encountered included "pm25", "pm10", "no2", "o3", and "co".
 
6. Measurement Endpoint Investigation
 
Endpoint tested:
 
GET https://api.openaq.org/v3/sensors/23/measurements
 
A successful HTTP 200 response was received, but the API returned zero measurement records for the tested sensor.
 
Lesson
 
HTTP 200 means the request was successfully processed. It does not guarantee that the response contains data.
 
Similarly, "None" returned by Python's ".get()" indicates that a requested field was missing or contained a null value. It does not necessarily mean that no measurements exist anywhere in the API.
 
Measurement availability requires further investigation using the API documentation and sensor-specific metadata.
 
Status: Measurement ingestion not yet implemented.
 
7. Raw JSON Landing
 
The first successful ingestion uses the India locations endpoint.
 
Current script: "test_openaq.py"
 
Core landing logic:
 
import json
from pathlib import Path
 
response.raise_for_status()
 
data = response.json()
 
raw_folder = Path("data/raw")
raw_folder.mkdir(parents=True, exist_ok=True)
 
file_path = raw_folder / "india_locations.json"
 
with open(file_path, "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4, ensure_ascii=False)
 
print("Status Code:", response.status_code)
print("Records fetched:", len(data.get("results", [])))
print("File saved at:", file_path)
 
Run from the project root:
 
python test_openaq.py
 
Expected output format:
 
Status Code: 200
Records fetched: 100
File saved at: data\raw\india_locations.json
 
The file was successfully created and its 100 location records were subsequently validated using DuckDB.
 
Important distinction
 
"meta.found" represents the total number of matching records reported by the API.
 
"len(data["results"])" counts only the records returned in the current response page.
 
8. Current Limitations
 
- Only one page of 100 locations is ingested.
- Pagination has not been implemented.
- Running the script again overwrites the existing local JSON file.
- Retries, logging, checkpoints, and incremental extraction have not yet been implemented.
- Location metadata is not the same as actual air-quality measurement readings.
 
9. Next Improvements
 
1. Add pagination to retrieve all available Indian locations.
2. Introduce retry handling and structured logging.
3. Add timestamped raw files to preserve ingestion history.
4. Upload raw JSON to Google Cloud Storage.
5. Investigate available sensor measurements and build measurement ingestion.
 
Key Takeaway
 
The first successful ingestion flow is:
 
OpenAQ API
    |
    v
Python requests
    |
    v
JSON response parsing
    |
    v
data/raw/india_locations.json
 
This is a working local raw-data landing pipeline, not yet a complete production ingestion system.
 
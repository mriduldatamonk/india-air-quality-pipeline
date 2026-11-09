"""
Purpose:
Analyse OpenAQ location and sensor metadata.

Input:
data/raw/india_locations.json

Output:
1. Total locations
2. Total sensors
3. Sensor distribution by parameter
4. Sample locations and sensor counts

Why:
Before building measurement ingestion, we need to
understand the available sensor inventory.
"""

import json
from collections import Counter
from pathlib import Path


# Step 1: Read the existing location metadata
file_path = Path("data/raw/india_locations_all.json")

with open(file_path, encoding="utf-8") as file:
    data = json.load(file)


# Step 2: Extract locations
locations = data.get("results", [])

# Step 3: Extract all sensors from nested locations
sensors = [
    sensor
    for location in locations
    for sensor in location.get("sensors", [])
]


# Step 4: Count sensors by parameter
parameter_counts = Counter(
    sensor.get("parameter", {}).get("name", "unknown")
    for sensor in sensors
)


# Step 5: Display results
print("TOTAL LOCATIONS:", len(locations))
print("TOTAL SENSORS:", len(sensors))

print("\nPARAMETER DISTRIBUTION:")

for parameter, count in parameter_counts.most_common():
    print(parameter, count)

print("\nSAMPLE LOCATIONS:")

for location in locations[:10]:
    print(
        location.get("id"),
        location.get("name"),
        "Sensors:",
        len(location.get("sensors", []))
    )
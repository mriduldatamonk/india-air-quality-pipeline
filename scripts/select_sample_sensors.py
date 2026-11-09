"""
In 9,706 sensors mein se kitne sensors actually historical air-quality measurements provide karte hain?

Iska jawab mile bina hum historical ingestion ka design final nahi karenge.





"""




"""
Purpose:
Select two representative sensors for each major air-quality parameter.

Input:
data/raw/india_locations_all.json

Output:
A sample of sensors for historical measurement availability testing.

Why:
We should test a small, diverse sensor sample before querying
the entire inventory of 9,706 sensors.
"""

import json
from pathlib import Path

file_path = Path("data/raw/india_locations_all.json")

with open(file_path, encoding="utf-8") as file:
    data = json.load(file)

locations = data.get("results", [])

target_parameters = [
    "pm25",
    "pm10",
    "no2",
    "co",
    "so2",
    "o3"
]

sample_sensors = []

for parameter in target_parameters:
    matches = []

    for location in locations:
        for sensor in location.get("sensors", []):
            sensor_parameter = (
                sensor.get("parameter", {}).get("name")
            )

            if sensor_parameter == parameter:
                matches.append({
                    "sensor_id": sensor.get("id"),
                    "parameter": sensor_parameter,
                    "location_id": location.get("id"),
                    "location_name": location.get("name")
                })

    sample_sensors.extend(matches[:2])

print("SELECTED SENSOR SAMPLE")
print("-" * 60)

for sensor in sample_sensors:
    print(
        f"Parameter: {sensor['parameter']} | "
        f"Sensor ID: {sensor['sensor_id']} | "
        f"Location: {sensor['location_name']}"
    )

print("-" * 60)
print("Total selected sensors:", len(sample_sensors))

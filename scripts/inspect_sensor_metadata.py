"""
BHAI, YE SCRIPT KYUN BANA RAHE HAIN?

Humne 12 sensors par historical measurement test kiya. Even, 12 months ke time window mein bhi
11 sensors ne zero records diye aur ek ne 100 records diye, isse direct apan ye claim nhi
kr skte ki woh 11 sensors ke pass historically koi data hi nahi tha.

Ab humein samajhna hai ki in sensors ki metadata details
mein kya difference hai.

ISKE BINA KYA HOGA?

Hum bina investigation ke kisi sensor ko inactive ya
unusable declare kar sakte hain.

YE SCRIPT KYA KAREGI?

Selected sensors ki metadata inventory se details nikalegi:
- Sensor ID
- Parameter name
- Parameter units
- Location name
- Sensor metadata

Abhi koi API call ya data ingestion nahi hogi.
Hum existing raw JSON ko inspect karenge.
"""

import json
from pathlib import Path

file_path = Path("data/raw/india_locations_all.json")

with open(file_path, encoding="utf-8") as file:
    data = json.load(file)

locations = data.get("results", [])

target_sensor_ids = {23, 12234789}

for location in locations:
    for sensor in location.get("sensors", []):

        if sensor.get("id") in target_sensor_ids:

            parameter = sensor.get("parameter", {})

            print("=" * 60)
            print("LOCATION:", location.get("name"))
            print("LOCATION ID:", location.get("id"))
            print("SENSOR ID:", sensor.get("id"))
            print("PARAMETER:", parameter.get("name"))
            print("UNITS:", parameter.get("units"))
            print("SENSOR METADATA:")
            print(json.dumps(sensor, indent=4))
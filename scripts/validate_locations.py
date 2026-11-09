import json
from pathlib import Path

file_path = Path("data/raw/india_locations_all.json")

with open(file_path, encoding="utf-8") as file:
    data = json.load(file)

locations = data.get("results", [])

location_ids = [location.get("id") for location in locations]

missing_ids = sum(location_id is None for location_id in location_ids)
unique_ids = len(set(location_ids))

missing_names = sum(
    not location.get("name")
    for location in locations
)

total_sensors = sum(
    len(location.get("sensors", []))
    for location in locations
)

print("TOTAL LOCATIONS:", len(locations))
print("UNIQUE LOCATION IDs:", unique_ids)
print("MISSING LOCATION IDs:", missing_ids)
print("MISSING LOCATION NAMES:", missing_names)
print("TOTAL SENSORS:", total_sensors)

if missing_ids == 0 and unique_ids == len(locations):
    print("\nVALIDATION PASSED")
else:
    print("\nVALIDATION FAILED")


# Ye kyun kar rahe hain?

# API se data fetch hona aur data ka valid hona do alag cheezein hain.
# - Unique IDs: duplicate locations toh nahi?
# - Missing IDs: kisi location ki identity missing toh nahi?
# - Missing names: incomplete metadata kitni hai?
# - Total sensors: ab complete inventory ka size kya hai?    
#We'll use limit=1000 instead of 100. That means fewer API calls.
# OpenAQ officially supports up to 1,000 records per page.


"""
Purpose:
Fetch all available Indian location metadata from OpenAQ.

Input:
OPENAQ_API_KEY from .env

Output:
data/raw/india_locations_all.json

Why:
Our existing dataset contains only the first 100 locations.
This script retrieves subsequent pages and combines the results.
"""

import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError("OPENAQ_API_KEY is missing from .env")

# API configuration
url = "https://api.openaq.org/v3/locations"

headers = {
    "X-API-Key": api_key
}

limit = 1000
page = 1

all_locations = []
seen_ids = set()

# Fetch locations page by page
while True:

    params = {
        "countries_id": 9,
        "limit": limit,
        "page": page
    }

    print(f"Fetching page {page}...")

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()
    locations = data.get("results", [])

    if not locations:
        print("No more records found.")
        break

    # Check for duplicate location IDs
    for location in locations:
        location_id = location["id"]

        if location_id in seen_ids:
            raise ValueError(
                f"Duplicate location ID detected: {location_id}"
            )

        seen_ids.add(location_id)
        all_locations.append(location)

    print(f"Records fetched on this page: {len(locations)}")

    # A short page means there are no further records
    if len(locations) < limit:
        break

    page += 1

# Prepare consolidated output
output = {
    "meta": {
        "country": "India",
        "countries_id": 9,
        "limit_per_page": limit,
        "pages_fetched": page,
        "total_locations": len(all_locations)
    },
    "results": all_locations
}

# Save output without overwriting the original file
output_folder = Path("data/raw")
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "india_locations_all.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(output, file, ensure_ascii=False, indent=4)

print("\nINGESTION COMPLETED")
print("Total locations:", len(all_locations))
print("Total pages fetched:", page)
print("Output file:", output_file)


# Code ka important logic samajh le
# - while True: pages fetch karta rahega.
# - page += 1: next page par jaata hai.
# - seen_ids: duplicate location IDs pakadta hai.
# - len(locations) < limit: agar page mein 1,000 se kam records aaye, toh fetching stop.
# - json.dump(): saare collected records ek JSON file mein save karta hai.
# Ek important baat: Agar API request fail hoti hai, 
# raise_for_status() error dega aur script output file save nahi karegi. 
# Isliye incomplete dataset ko complete samajhne ka risk kam hoga.
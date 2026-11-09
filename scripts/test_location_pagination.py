import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

url = "https://api.openaq.org/v3/locations"

headers = {
    "X-API-Key": api_key
}

for page in [1, 2, 3]:
    params = {
        "countries_id": 9,
        "limit": 100,
        "page": page
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    response.raise_for_status()
    data = response.json()

    locations = data.get("results", [])

    print(f"Page: {page}")
    print(f"Records: {len(locations)}")
    print(f"First Location ID: {locations[0]['id'] if locations else 'No data'}")
    print("-" * 30)
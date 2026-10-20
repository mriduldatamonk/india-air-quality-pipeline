import os


import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError("OPENAQ_API_KEY is missing from .env")

url = "https://api.openaq.org/v3/locations" 

headers ={
    "X-API-KEY": api_key
}


response = requests.get(url, headers=headers, params={"countries_id": 9,"limit": 100}, timeout=30)

import json

from pathlib import Path 

response.raise_for_status()
data = response.json()

raw_folder = Path("data/raw")
raw_folder.mkdir(parents=True, exist_ok=True)

file_path = raw_folder / "india_locations.json"

with open(file_path, "w", encoding="utf-8") as file:
    json.dump(data, file, ensure_ascii=False, indent=4)

print("Status Code:", response.status_code)
print("Records Fetched:", len(data.get("results", [])))
print("File saved at:", file_path)
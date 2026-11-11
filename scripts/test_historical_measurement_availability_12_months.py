
"""
BHAI, YE SCRIPT KYU BANA RAHE HAIN?

Pichhle experiment mein humne 12 sensors ka last 30 days
ka historical data check kiya tha.

Result:
- 11 sensors par zero records mile.
- 1 SO2 sensor par 100 records mile.

Lekin 30 din mein data na milne ka matlab ye nahi ki
sensor ke paas purana historical data bhi nahi hai.

IS CHECK KI ZAROORAT KYUN HAI?

Agar hum sirf 30-day result dekhkar sensors ko unavailable
maan lenge, toh purana useful historical data miss ho sakta hai.

ISKE BINA KYA HOGA?

Hum galat conclusion nikal sakte hain ki sensor se
historical data kabhi available hi nahi tha.

YE SCRIPT KYA KAREGI?

1. Wahi 12 selected sensors check karegi.
2. Pichhle 365 din ka data request karegi.
3. Har sensor ke returned records count karegi.
4. API ka reported total count print karegi.

OUTPUT KA USE:

30-day aur 365-day results compare karke hum
measurement ingestion ki date range decide karenge.

IMPORTANT:
Ye availability test hai.
Data ko abhi kisi file, data lake ya warehouse mein
save nahi kiya jayega.
"""


""" OpenAQ measurements endpoint date filters aur pagination support karta hai. Hum limit=100 aur page=1 hi rakhenge, kyunki abhi sirf availability check karni hai, not full historical ingestion.
Agar Records returned: 100 aur API found: >100 aaye, toh iska matlab total records 100 se zyada hain; sirf pehle 100 humne dekhe hain.
"""

import os
from datetime import datetime, timedelta, timezone

import requests
from dotenv import load_dotenv


# Load API key from .env
load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError("OPENAQ_API_KEY is missing from .env")


headers = {
    "X-API-Key": api_key
}


# Rolling 365-day historical window
datetime_to = datetime.now(timezone.utc)
datetime_from = datetime_to - timedelta(days=365)

date_from = (
    datetime_from.isoformat(timespec="seconds")
    .replace("+00:00", "Z")
)

date_to = (
    datetime_to.isoformat(timespec="seconds")
    .replace("+00:00", "Z")
)


# Same 12 sensors used in the 30-day experiment
sensors = [
    {"id": 23, "parameter": "pm25"},
    {"id": 13864, "parameter": "pm25"},
    {"id": 26, "parameter": "pm10"},
    {"id": 31, "parameter": "pm10"},
    {"id": 13866, "parameter": "no2"},
    {"id": 28, "parameter": "no2"},
    {"id": 27, "parameter": "co"},
    {"id": 33, "parameter": "co"},
    {"id": 12234789, "parameter": "so2"},
    {"id": 393, "parameter": "so2"},
    {"id": 24, "parameter": "o3"},
    {"id": 29, "parameter": "o3"}
]


print("12-MONTH HISTORICAL MEASUREMENT AVAILABILITY TEST")
print("Date from:", date_from)
print("Date to:", date_to)
print("=" * 75)


for sensor in sensors:

    sensor_id = sensor["id"]
    parameter = sensor["parameter"]

    url = (
        f"https://api.openaq.org/v3/sensors/"
        f"{sensor_id}/measurements"
    )

    params = {
        "datetime_from": date_from,
        "datetime_to": date_to,
        "limit": 100,
        "page": 1
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    measurements = data.get("results", [])
    meta = data.get("meta", {})

    print(
        f"Sensor ID: {sensor_id} | "
        f"Parameter: {parameter} | "
        f"Records returned: {len(measurements)} | "
        f"API found: {meta.get('found')}"
    )


print("=" * 75)
print("12-MONTH AVAILABILITY TEST COMPLETED")

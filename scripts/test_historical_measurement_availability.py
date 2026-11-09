
"""
BHAI, YE SCRIPT KYUN BANA RAHE HAIN?

Abhi tak humne India ki 775 locations aur unke 9,706
sensors ki details collect kar li hain.

Lekin ek important sawaal abhi bhi baaki hai:

Kya in sensors se actual air-quality readings bhi mil rahi hain?

Sensor ki details mil jaana aur us sensor ka historical
measurement data available hona, dono alag baatein hain.

IS CHECK KI ZAROORAT KYUN HAI?

Maan le kisi sensor ki details API mein registered hain,
lekin usse pichhle 30 din mein koi reading nahi aayi.

Agar hum bina check kiye saare 9,706 sensors ka data
ingest karne lag gaye, toh:
1. Bahut saari unnecessary API requests ho sakti hain.
2. Empty datasets download ho sakte hain.
3. API quota aur processing time waste ho sakta hai.
4. Humein actual data availability ka pata nahi chalega.

ISKE BINA KYA HOGA?

Hum sensor inventory ko galti se available measurement
data samajh sakte hain aur galat ingestion strategy bana
sakte hain.

YE SCRIPT KYA KAREGI?

1. Chune hue 12 sensors ko check karegi.
2. Pichhle 30 din ka historical data maangegi.
3. Har sensor ke liye returned measurement records count karegi.
4. API ka reported total count bhi print karegi.

OUTPUT KA USE:

Is test ke results se hum decide karenge ki historical
measurement ingestion ko kaise design karna hai.

IMPORTANT:
Ye sirf availability test hai. Abhi measurements ko
kisi JSON file, data lake ya warehouse mein save nahi karenge.
"""

import os
from datetime import datetime, timedelta, timezone

import requests
from dotenv import load_dotenv


# .env file se OpenAQ API key load karo
load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError("OPENAQ_API_KEY is missing from .env")


# OpenAQ API authentication
headers = {
    "X-API-Key": api_key
}


# Historical date range: last 30 days
datetime_to = datetime.now(timezone.utc)
datetime_from = datetime_to - timedelta(days=30)

date_from = (
    datetime_from.isoformat(timespec="seconds")
    .replace("+00:00", "Z")
)

date_to = (
    datetime_to.isoformat(timespec="seconds")
    .replace("+00:00", "Z")
)


# Pilot sample: 2 sensors for each of 6 major parameters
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


print("HISTORICAL MEASUREMENT AVAILABILITY TEST")
print("Date from:", date_from)
print("Date to:", date_to)
print("=" * 70)


# Har selected sensor ke liye API request bhejo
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


print("=" * 70)
print("AVAILABILITY TEST COMPLETED")

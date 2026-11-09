# 04 – India Location and Sensor Data Profiling

## 1. Business Objective

The objective of this activity is to understand the structure and coverage of air-quality monitoring metadata available through the OpenAQ API before implementing large-scale measurement ingestion.

The project aims to collect raw air-quality measurements from monitoring stations across India.

Before designing the ingestion pipeline, we need to understand the available monitoring locations, associated sensors, and supported measurement parameters.

## 2. Problem Statement

The OpenAQ Locations API returns monitoring location metadata along with nested sensor information.

However, the availability of a sensor does not necessarily guarantee that it has historical or recent measurement records.

We therefore need to profile the available metadata before initiating large-scale measurement extraction.

## 3. Input Dataset

**Source:** OpenAQ API v3

**Endpoint:** `/v3/locations`

**Input file:** `data/raw/india_locations.json`

**Current extraction:** First page of 100 Indian locations.

## 4. Profiling Activities

The Python script `scripts/profile_locations.py` performs the following activities:

1. Reads the raw JSON location metadata.
2. Extracts monitoring locations.
3. Flattens the nested sensor information for analysis.
4. Calculates the total number of discovered sensors.
5. Groups sensors by measurement parameter.
6. Displays sample locations and their sensor counts.

## 5. Why Is This Important?

The profiling output helps us:

- Understand the distribution of measurement parameters.
- Estimate the potential scale of sensor-level API extraction.
- Identify the types of pollution measurements available.
- Design the measurement ingestion strategy.
- Plan downstream data validation and warehouse modelling.

## 6. Important Limitation

Sensor metadata does not guarantee measurement availability.

A separate measurement availability assessment is required before estimating actual data volume or finalising the historical extraction strategy.

Additionally, the current dataset contains only the first 100 locations returned by the API. Complete India-wide coverage requires pagination.

## 7. Expected Outcome

A structured summary of the available monitoring locations, sensor inventory, and measurement parameter distribution.

This information will be used as an input to the next stage: sensor-level measurement availability assessment and raw measurement ingestion.

<!--      Output of running profile_locations.py file

python scripts/profile_locations.py


TOTAL LOCATIONS: 100
TOTAL SENSORS: 1058

PARAMETER DISTRIBUTION:
pm25 141
co 138
no2 136
o3 130
so2 126
pm10 117
no 50
nox 49
relativehumidity 43
wind_direction 43
wind_speed 43
temperature 42

SAMPLE LOCATIONS:
12 SPARTAN - IIT Kanpur Sensors: 1
13 Delhi Technological University, Delhi - CPCB Sensors: 3
15 IGI Airport Sensors: 5
16 Civil Lines Sensors: 4
17 R K Puram, Delhi - DPCC Sensors: 18
50 Punjabi Bagh, Delhi - DPCC Sensors: 18
103 Income Tax Office, Delhi - CPCB Sensors: 5
235 Anand Vihar, New Delhi - DPCC Sensors: 18
236 Mandir Marg, Delhi - DPCC Sensors: 6
286 Collectorate - Gaya - BSPCB Sensors: 5 -->
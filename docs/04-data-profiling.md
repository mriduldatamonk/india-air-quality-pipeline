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



## Complete India Inventory Profiling – 9 November 2026

### Dataset Overview

The profiling was extended from the initial 100-location sample to the complete discovered inventory of 775 Indian locations.

| Metric | Result |
|---|---:|
| Total locations | 775 |
| Total sensors | 9,706 |
| Distinct parameters | 15 |
| Average sensors per location | 12.52 |

### Parameter Distribution

| Parameter | Sensor Count |
|---|---:|
| pm25 | 1,078 |
| no2 | 1,013 |
| co | 1,002 |
| pm10 | 991 |
| so2 | 975 |
| o3 | 972 |
| relativehumidity | 623 |
| temperature | 621 |
| no | 589 |
| nox | 589 |
| wind_direction | 570 |
| wind_speed | 567 |
| pm1 | 57 |
| um003 | 56 |
| pressure | 3 |

### Key Findings

- PM2.5 has the highest sensor representation, with 1,078 sensors.
- Six major air-quality parameters (PM2.5, PM10, NO2, CO, SO2 and O3) have substantial sensor representation.
- Meteorological parameters such as temperature, relative humidity and wind measurements are also present.
- PM1, UM003 and pressure have relatively low representation.
- The initial 100-location sample contained 12 parameters, whereas the complete inventory contains 15.

### Engineering Implications

- Sensor inventory can guide the selection of parameters and sensors for historical measurement ingestion.
- Low-frequency parameters may require separate availability checks.
- Sensor metadata counts must not be interpreted as proof of active measurement availability.

### Limitation

This profiling covers sensor metadata associated with the 775 discovered locations. It does not establish whether every sensor has historical readings, continuous measurements or recent activity.

A separate measurement availability assessment is required before designing the full historical ingestion workload.
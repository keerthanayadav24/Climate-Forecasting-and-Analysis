
import requests
import pandas as pd
import time
import os
import re
from datetime import date, timedelta

# =========================================================
# CONFIGURATION
# =========================================================

START_DATE = "2016-01-01"

# Historical ERA5 data has approximately a 5-day delay
END_DATE = (date.today() - timedelta(days=5)).isoformat()

OUTPUT_FILE = "new_fetch.csv"


# =========================================================
# CLIMATEWISE - ALL 28 STATES AND 8 UNION TERRITORIES
# Selected representative cities for climate analysis
# =========================================================

locations = {

    # -------------------- 28 STATES --------------------

 "Bihar": [
    "Patna", "Gaya", "Muzaffarpur"
]
}


# =========================================================
# HELPERS
# =========================================================

def normalize(text):
    return re.sub(r"[^a-z]", "", text.lower())


def get_coordinates(city, state):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": f"{city}, {state}",
        "count": 10,
        "language": "en",
        "format": "json",
        "countryCode": "IN"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    results = response.json().get("results", [])

    if not results:
        raise ValueError(f"No location found for {city}, {state}")

    exact_matches = [
        result for result in results
        if normalize(result.get("name", "")) == normalize(city)
        and result.get("country_code") == "IN"
    ]

    if not exact_matches:
        raise ValueError(
            f"No exact city match for {city}, {state}. "
            f"Check geocoding results manually."
        )

    # Prefer a result whose administrative area matches the state.
    # Chandigarh is a special case: it is a Union Territory.
    if city == "Chandigarh":
        selected = exact_matches[0]
    else:
        state_matches = [
            result for result in exact_matches
            if normalize(result.get("admin1", "")) == normalize(state)
        ]

        if not state_matches:
            raise ValueError(
                f"Could not verify the state for {city}. "
                f"Geocoding results: {exact_matches}"
            )

        selected = state_matches[0]

    print(
        f"Resolved {city}: "
        f"{selected['latitude']}, {selected['longitude']} "
        f"({selected.get('admin1', 'Unknown area')})"
    )

    return selected["latitude"], selected["longitude"]


# =========================================================
# FETCH WEATHER DATA
# =========================================================

all_data = []
failed_cities = []

print("Starting ClimateWise data update")
print("Date range:", START_DATE, "to", END_DATE)

for state, cities in locations.items():

    for city in cities:

        print(f"\nFetching {city}, {state}...")

        try:

            lat, lon = get_coordinates(city, state)

            url = "https://archive-api.open-meteo.com/v1/archive"

            params = {
                "latitude": lat,
                "longitude": lon,
                "start_date": START_DATE,
                "end_date": END_DATE,
                "daily": (
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_sum,"
                    "wind_speed_10m_max"
                ),
                "timezone": "auto"
            }

            response = requests.get(
                url,
                params=params,
                timeout=90
            )

            response.raise_for_status()

            daily = response.json().get("daily")

            if not daily or not daily.get("time"):
                raise ValueError("No daily weather data returned")

            city_df = pd.DataFrame({
                "Date": daily["time"],
                "State_UT": state,
                "City": city,
                "Temp_Max": daily["temperature_2m_max"],
                "Temp_Min": daily["temperature_2m_min"],
                "Rainfall": daily["precipitation_sum"],
                "WindSpeed": daily["wind_speed_10m_max"]
            })

            all_data.append(city_df)

            print(f"Successfully fetched {len(city_df)} records")

        except Exception as e:

            print(f"FAILED: {city} - {e}")
            failed_cities.append((state, city, str(e)))

        time.sleep(2)


# =========================================================
# UPDATE EXISTING DATASET
# =========================================================

if not all_data:
    print("\nNo data fetched. Existing CSV remains unchanged.")
    raise SystemExit

new_df = pd.concat(all_data, ignore_index=True)

new_df["Date"] = pd.to_datetime(new_df["Date"])

if os.path.exists(OUTPUT_FILE):

    old_df = pd.read_csv(OUTPUT_FILE)
    old_df["Date"] = pd.to_datetime(old_df["Date"])

    updated_df = pd.concat(
        [old_df, new_df],
        ignore_index=True
    )

else:
    updated_df = new_df.copy()

# Remove duplicate city-date entries
updated_df = updated_df.drop_duplicates(
    subset=["Date", "State_UT", "City"],
    keep="last"
)

updated_df = updated_df.sort_values(
    ["State_UT", "City", "Date"]
)

updated_df.to_csv(OUTPUT_FILE, index=False)

# =========================================================
# FINAL REPORT
# =========================================================

print("\n====================================")
print("CLIMATEWISE DATA UPDATE COMPLETED")
print("====================================")

print("Records fetched:", len(new_df))
print("Total records:", len(updated_df))
print("Cities in updated dataset:", updated_df["City"].nunique())

print(
    "Available date range:",
    updated_df["Date"].min(),
    "to",
    updated_df["Date"].max()
)

print("\nFailed cities:")

if failed_cities:
    for state, city, error in failed_cities:
        print(f"{city}, {state}: {error}")
else:
    print("None")

print("\nSaved file:", OUTPUT_FILE)

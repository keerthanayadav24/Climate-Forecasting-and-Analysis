import requests
import pandas as pd
import time
import os

# =========================================================
# INDIA WEATHER DATA FETCHER
# =========================================================

locations = {

   "Puducherry": [
        ("Puducherry", 11.9416, 79.8083)
    ]
}

# =========================================================
# EMPTY LIST TO STORE DATA
# =========================================================

all_data = []

# =========================================================
# FETCH DATA
# =========================================================

for state_ut, cities in locations.items():

    for city, lat, lon in cities:

        print(f"\nFetching data for {city}, {state_ut}...")

        url = (
            f"https://archive-api.open-meteo.com/v1/archive?"
            f"latitude={lat}&longitude={lon}"
            f"&start_date=2016-01-01"
            f"&end_date=2026-05-17"
            f"&daily="
            f"temperature_2m_max,"
            f"temperature_2m_min,"
            f"precipitation_sum,"
            f"windspeed_10m_max"
            f"&timezone=auto"
        )

        try:

            response = requests.get(url, timeout=30)

            if response.status_code != 200:
                print(f"Failed request for {city}")
                continue

            data = response.json()

            if "daily" not in data:
                print(f"No data available for {city}")
                continue

            daily = data["daily"]

            for i in range(len(daily["time"])):

                row = {
                    "Date": daily["time"][i],
                    "State_UT": state_ut,
                    "City": city,
                    "Temp_Max": daily["temperature_2m_max"][i],
                    "Temp_Min": daily["temperature_2m_min"][i],
                    "Rainfall": daily["precipitation_sum"][i],
                    "WindSpeed": daily["windspeed_10m_max"][i]
                }

                all_data.append(row)

            print(f"{city} completed successfully!")

        except Exception as e:

            print(f"Error fetching {city}: {e}")

        # Prevent API overload
        time.sleep(2)

# =========================================================
# CREATE DATAFRAME
# =========================================================

df = pd.DataFrame(all_data)

# =========================================================
# APPEND DATA TO CSV
# =========================================================

file_exists = os.path.isfile("India_weather.csv")

df.to_csv(
    "India_weather.csv",
    mode="a",
    header=not file_exists,
    index=False
)

# =========================================================
# OUTPUT
# =========================================================

print("\nData Added Successfully!")

print("\nRows Added:")
print(df.shape)

print("\nFirst 5 Rows:")
print(df.head())
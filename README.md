# ClimateWise – Indian Climate Forecasting and Analysis

**ClimateWise** is a climate analytics, clustering, and forecasting platform built with Python and Streamlit for monitoring, analyzing, and forecasting weather patterns, climate zones, extreme events, and travel/gardening recommendations across Indian states and cities.

---

## Project Overview

ClimateWise analyzes historical daily weather data from **1 January 2016 to 25 November 2026** collected from the **Open-Meteo Historical Weather API**. The application is organized around four core modules—**Data Collection & Cleaning**, **Climate Data Analysis**, **K-Means Clustering**, and **Weather Forecasting**—alongside an **AI Climate Advisor** for travel planning and urban terrace gardening.

---

## Dataset Information

- **Source:** [Open-Meteo Historical Weather API](https://open-meteo.com/) (`https://archive-api.open-meteo.com/v1/archive`) and Open-Meteo Geocoding API (`https://geocoding-api.open-meteo.com/v1/search`).
- **Date Range:** `2016-01-01` to `2026-11-25`
- **Primary Datasets:**
  - `new_fetch.csv` — Raw merged dataset (`191,136` records across `48` cities and `22` States/Union Territories).
  - `cleaned_new_fetch.csv` — Cleaned and validated dataset (`191,136` records, `48` cities, `22` States/UTs, `0` missing values, `0` duplicates).
- **Columns:** `Date`, `State_UT`, `City`, `Temp_Max`, `Temp_Min`, `Rainfall`, `WindSpeed`
- **Collection Scope Note:** The broader collection plan covers `80` proposed cities across India's 28 States and 8 Union Territories. Not all planned locations have been fetched yet because some requests encountered API rate limits or geocoding failures; `fetch_climate_data.py` supports incremental batch fetching and merges new records into `new_fetch.csv`.

---

## Application Modules & Features

### 1. Data Collection, Cleaning & Validation
- **`fetch_climate_data.py`**:
  - Resolves Indian city coordinates via the Open-Meteo Geocoding API (`countryCode="IN"`) with normalized city and state (`admin1`) verification.
  - Fetches daily `temperature_2m_max`, `temperature_2m_min`, `precipitation_sum`, and `wind_speed_10m_max` (`timezone="auto"`).
  - Merges newly fetched records into `new_fetch.csv`, deduplicates on `["Date", "State_UT", "City"]` (keeping the latest entry), sorts by `["State_UT", "City", "Date"]`, and reports any failed cities.
- **`clean_data.py`**:
  - Loads `new_fetch.csv`, validates required columns, parses `Date`, and coerces numeric columns (`Temp_Max`, `Temp_Min`, `Rainfall`, `WindSpeed`).
  - Drops rows with invalid dates, missing identifiers, or missing values.
  - Removes exact duplicates and duplicate `["Date", "State_UT", "City"]` records (`keep="last"`).
  - Clips negative `Rainfall` values to `0`, checks for `Temp_Max < Temp_Min` and negative `WindSpeed`, sorts records, and writes `cleaned_new_fetch.csv` with a validation summary.
- **`validate.py`**:
  - Inspects `new_fetch.csv` and prints the top 10 highest rainfall, top 10 highest `Temp_Max`, and bottom 10 lowest `Temp_Min` observations for extreme-value verification.

### 2. Climate Data Analysis (`India_Overview.py` & `pages/State_City_Analytics.py`)
- **India Overview (`India_Overview.py`)**:
  - Country-wide KPI cards: average maximum temperature (°C), average rainfall (mm), average wind speed (km/h), total States/UTs, and total cities.
  - Historical India-wide average maximum temperature trend line chart.
  - Top 10 warmest states during summer (March–May, mean `Temp_Max`).
  - Top 10 states with highest monsoon rainfall (June–September, median `Rainfall`).
  - City-level scatter plot comparing average `Temp_Max` vs. average `Rainfall`.
- **State & City Analytics (`pages/State_City_Analytics.py`)**:
  - Interactive sidebar filters for `State_UT` and `City`, displaying latest city metrics, temperature trend line chart, and rainfall area chart.
  - **Rainfall Anomaly Detection:** Uses `IsolationForest(contamination=0.05, random_state=42)` on city rainfall to flag and tabulate extreme rainfall events.
  - **Heatwave Detection:** Computes a derived `Heat_Index = Temp_Max - (WindSpeed * 0.2) + (Rainfall * 0.05)` and flags days where the 3-day rolling mean exceeds `35`.

### 3. K-Means Clustering (`India_Overview.py`)
- Aggregates weather metrics at the city level (`Temp_Max`, `Temp_Min`, `Rainfall`, `WindSpeed`) and engineers two additional features:
  - `Temp_Range` (`Temp_Max - Temp_Min`)
  - `Rainfall_Variability` (standard deviation of city `Rainfall`)
- Uses all six features (`Temp_Max`, `Temp_Min`, `Rainfall`, `WindSpeed`, `Temp_Range`, `Rainfall_Variability`) scaled with `StandardScaler`.
- Evaluates `KMeans(n_clusters=k, random_state=42)` across `K = 2` to `7` using the **Silhouette Score**, automatically selecting the `K` with the highest score rather than assuming a fixed number of clusters.
- Displays the clustered city table and an interactive scatter plot (`Temp_Max` vs. `Rainfall`, sized by `WindSpeed`).

### 4. Weather Forecasting (`pages/State_City_Analytics.py`)
- **Library & Model:** Uses **Prophet** (`prophet.Prophet`) configured with `yearly_seasonality=True`, `weekly_seasonality=False`, and `daily_seasonality=False`.
- **Temperature Forecasting:** Fits Prophet on city-level `Date` (`ds`) and `Temp_Max` (`y`).
- **Rainfall Forecasting:** Fits Prophet on city-level `Date` (`ds`) and `Rainfall` (`y`), clipping predicted `yhat` and `yhat_lower` values at `0` to prevent negative rainfall predictions.
- **Forecast Horizon Options:** `30`, `60`, or `90` days.
- **Prediction Intervals & Visualization:** Plots the most recent 90 days of historical observations alongside the forecasted values (`yhat`) and shaded uncertainty intervals (`yhat_lower` to `yhat_upper`) using Plotly, along with a predicted average temperature metric and a forecast data table.

### 5. AI Climate Advisor (`pages/AI_Climate_Advisor.py`)
- **Travel Planner:** Computes a rule-based destination travel score (0–100) from temperature, rainfall, and wind speed, highlights weather risk, and generates a monthly travel calendar with the top 3 months to visit.
- **Terrace Gardener:** Evaluates plant suitability against thermal ranges defined in `plant_profiles.py`, provides watering and heat-stress guidance, and lists suitable plants for the selected city.

---

## Technologies Used

- **Language:** Python 3.9+
- **Web Framework:** Streamlit
- **Data Processing:** Pandas, NumPy
- **Visualization:** Plotly (`plotly.express`, `plotly.graph_objects`), Matplotlib, Seaborn
- **Machine Learning & Forecasting:** Scikit-Learn (`KMeans`, `StandardScaler`, `silhouette_score`, `IsolationForest`), Prophet
- **HTTP Client:** Requests

---

## Project Structure

```text
Climate-Forecasting-and-Analysis/
├── pages/
│   ├── AI_Climate_Advisor.py     # Travel Planner & Terrace Gardener assistant
│   └── State_City_Analytics.py   # City trends, Prophet forecasting, anomalies & heatwaves
├── India_Overview.py             # Main Streamlit entry point & K-Means clustering
├── fetch_climate_data.py         # Open-Meteo historical weather fetcher
├── clean_data.py                 # Data cleaning and validation pipeline
├── validate.py                   # Extreme-value sanity checks on raw data
├── plant_profiles.py             # Plant thermal tolerance profiles
├── new_fetch.csv                 # Raw merged historical weather dataset
├── cleaned_new_fetch.csv         # Cleaned weather dataset used by the app
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore rules
├── CONTRIBUTING.md               # Contribution guidelines
├── LICENSE                       # MIT License
└── README.md                     # Project documentation
```

---

## Installation & Running

1. **Clone the repository:**
   ```bash
   git clone https://github.com/keerthanayadav24/Climate-Forecasting-and-Analysis.git
   cd Climate-Forecasting-and-Analysis
   ```

2. **Create and activate a virtual environment (recommended):**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Streamlit application:**
   ```bash
   streamlit run India_Overview.py
   ```
   Open `http://localhost:8501` in your browser and use the sidebar to switch between **India Overview**, **State City Analytics**, and **AI Climate Advisor**.

5. **Refresh or validate the dataset (optional):**
   ```bash
   python fetch_climate_data.py
   python clean_data.py
   python validate.py
   ```

---

## Author

**Keerthana S Yadav** — [@keerthanayadav24](https://github.com/keerthanayadav24)

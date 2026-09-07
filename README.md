# Indian Climate

A comprehensive climate analytics and machine learning platform for monitoring, analyzing, and forecasting weather patterns, climate clusters, extreme events, and agricultural/travel recommendations across Indian states and cities.

---

## Project Overview

**Indian Climate** provides data-driven climate intelligence for India using historical weather metrics spanning 2016 to 2026. Built with Python and Streamlit, the platform combines interactive visualization dashboards, statistical modeling, machine learning clustering, time-series forecasting, and intelligent advisory engines for travel and urban terrace gardening.

---

## Features

- **🇮🇳 India Climate Intelligence Dashboard (`India_Overview.py`)**
  - **KPI Metrics:** Country-wide average maximum temperature, rainfall, wind speed, state count, and city coverage.
  - **Temperature Trends:** Time-series line chart of historical average maximum temperatures across India.
  - **Seasonal Insights:** Top 10 warmest states during summer (March–May) and top monsoon rainfall states (June–September).
  - **City Climate Comparison:** Scatter plot analysis comparing maximum temperature vs. rainfall across cities.
  - **Climate Zone Clustering:** Unsupervised K-Means clustering (with automated Silhouette Score evaluation) grouping Indian cities into distinct climate categories (e.g., *Hot & Dry*, *Humid & Rainy*, *Moderate Climate*).

- **📍 City & State Analytics (`pages/State_City_Analytics.py`)**
  - **Interactive Filtering:** Filter climate records by State/UT and specific Indian cities.
  - **Detailed Trends:** Specific temperature trend line charts and rainfall area charts.
  - **Time-Series Temperature Forecasting:** Prophet predictive model offering 30, 60, and 90-day temperature forecasts with confidence intervals.
  - **Rainfall Forecasting:** Prophet model for predicting future rainfall patterns.
  - **Rainfall Anomaly Detection:** Isolation Forest machine learning algorithm to detect extreme or abnormal rainfall events.
  - **Heatwave Detection:** Derived rolling Heat Index algorithm identifying potential heatwave conditions.

- **🧠 AI Climate Advisor (`pages/AI_Climate_Advisor.py`)**
  - **🌍 Travel Planner:** Destination-specific weather risk scoring (0–100), monthly breakdown, travel rating calendar, and seasonal recommendations.
  - **🌱 Terrace Gardener:** Plant suitability checker matching selected plants (from `plant_profiles.py`) with city climate data, heat stress indicators, watering schedule recommendations, and alternative crop suggestions.

- **📊 Comprehensive Data Analysis Notebook (`climate_analysis.ipynb`)**
  - Exploratory data analysis (EDA), statistical summary distributions, time-series visualizations, and correlation heatmaps.

---

## Technologies Used

- **Language:** Python 3.9+
- **Web Application Framework:** Streamlit
- **Data Processing & Analytics:** Pandas, NumPy
- **Data Visualization:** Plotly Express, Plotly Graph Objects, Matplotlib, Seaborn
- **Machine Learning & Time-Series Forecasting:** Scikit-Learn (K-Means, Isolation Forest, StandardScaler, Silhouette Score), Facebook Prophet
- **API Communication:** Requests (Open-Meteo API)

---

## Project Structure

```text
Indian Climate/
├── pages/
│   ├── AI_Climate_Advisor.py   # Smart travel and gardening advisor page
│   └── State_City_Analytics.py # City-level analytics, forecasting & anomaly detection
├── clean_data.py               # Data cleaning and preprocessing script
├── cleaned_india_weather.csv   # Cleaned primary weather dataset
├── climate_analysis.ipynb      # Jupyter Notebook for exploratory data analysis
├── DADV Project.code-workspace # VS Code workspace file (local)
├── fetch_climate_data.py       # Script fetching historical weather from Open-Meteo API
├── fetch_plant_data.py         # Script fetching plant species metadata
├── Front pages.docx            # Project documentation / cover pages
├── india_climate_2016_2026.csv # Full decade weather dataset
├── India_Overview.py           # Main Streamlit application entry point
├── India_weather.csv           # Raw combined weather dataset
├── plant_knowledge.csv         # Plant characteristics dataset
├── plant_profiles.py           # Plant thermal tolerance dictionary profiles
├── Report.docx                 # Project formal report document
├── .gitignore                  # Git ignore configuration
├── CONTRIBUTING.md             # Guidelines for contributing
├── LICENSE                     # MIT License
├── README.md                   # Project documentation
└── requirements.txt            # Python package dependencies
```

---

## Data Sources

1. **Weather Data:** Historical daily weather metrics (maximum temperature, minimum temperature, precipitation, wind speed) fetched via the public **[Open-Meteo Archive API](https://open-meteo.com/)** (start date: 2016-01-01 to 2026). No API key required.
2. **Plant Metadata:** Botanical attributes and species list retrieved via the Perenual API and curated into `plant_knowledge.csv` and `plant_profiles.py`.

---

## How It Works

1. **Data Ingestion & Cleaning:** `fetch_climate_data.py` queries weather endpoints for Indian locations and appends daily readings. `clean_data.py` handles missing value imputation, deduplication, datetime formatting, and bounds checking.
2. **Dashboard Analytics:** `India_Overview.py` loads `cleaned_india_weather.csv` and computes aggregations, bar charts, and K-Means climate clusters dynamically.
3. **Forecasting & Anomaly Detection:** `pages/State_City_Analytics.py` fits a `Prophet` model on historical city series to predict future temperatures/rainfall and applies `IsolationForest` to spot extreme weather outliers.
4. **Intelligent Advisory:** `pages/AI_Climate_Advisor.py` evaluates recent weather readings against plant thermal bounds and travel threshold rules to provide actionable suggestions.

---

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/Indian-Climate.git
   cd "Indian Climate"
   ```

2. **Create and activate a virtual environment (recommended):**
   - **Windows:**
     ```bash
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run

Launch the main Streamlit dashboard application using:

```bash
streamlit run India_Overview.py
```

The application will automatically open in your default browser at `http://localhost:8501`. Navigation to **State & City Analytics** and **AI Climate Advisor** is available via the Streamlit sidebar menu.

---

## Data Generation / Updating

If you wish to refresh or update the underlying datasets:

- **Fetch Fresh Weather Data:**
  ```bash
  python fetch_climate_data.py
  ```
- **Clean Raw Weather Data:**
  ```bash
  python clean_data.py
  ```
- **Fetch Plant Metadata:**
  ```bash
  python fetch_plant_data.py
  ```

---

## Notebook

To run the exploratory data analysis notebook locally:

```bash
jupyter notebook climate_analysis.ipynb
```

---

## Project Documentation

Detailed project reports and presentation front pages are available in the repository root:
- `Report.docx`: Comprehensive project documentation and methodology report.
- `Front pages.docx`: Project cover pages and title details.

---

## Future Improvements

- Map-based geospatial visualization of weather stations using PyDeck or Folium.
- Real-time live weather API integration for current-day alerts.
- Extended deep learning time-series models (LSTM / Neural Prophet).

---

## Author

**Keerthana S Yadav**  
*Project Creator & Developer*

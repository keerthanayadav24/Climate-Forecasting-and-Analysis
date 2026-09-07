import streamlit as st
import pandas as pd
import plotly.express as px
from prophet import Prophet
import requests
from sklearn.ensemble import IsolationForest


# PAGE CONFIG

st.set_page_config(
    page_title="State & City Analytics",
    layout="wide"
)


# LOAD DATA


@st.cache_data
def load_data():
    df = pd.read_csv("cleaned_india_weather.csv")
    df = df.round(2)
    df["Date"] = pd.to_datetime(df["Date"])
    return df

df = load_data()


# TITLE

st.title("📍City Climate Analytics")


# SIDEBAR

st.sidebar.title("Filters")

state_selected = st.sidebar.selectbox(
    "Select State/UT",
    sorted(df["State_UT"].unique())
)

filtered_state = df[
    df["State_UT"] == state_selected
]

city_selected = st.sidebar.selectbox(
    "Select City",
    sorted(filtered_state["City"].unique())
)

city_df = filtered_state[
    filtered_state["City"] == city_selected
]


# KPI CARDS


latest = city_df.sort_values("Date").iloc[-1]

avg_temp = latest["Temp_Max"]
avg_rain = latest["Rainfall"]
avg_wind = latest["WindSpeed"]

col1, col2, col3 = st.columns(3)

col1.metric("Average Max Temp", f"{avg_temp} °C")
col2.metric("Average Rainfall", f"{avg_rain} mm")
col3.metric("Average Wind Speed", f"{avg_wind} km/h")


# TEMPERATURE TREND


st.subheader("Temperature Trend")

fig_temp = px.line(
    city_df,
    x="Date",
    y="Temp_Max",
    title=f"Temperature Trend - {city_selected}",
    template="plotly_dark"
)

st.plotly_chart(fig_temp, use_container_width=True)


# RAINFALL TREND


st.subheader("Rainfall Trend")

fig_rain = px.area(
    city_df,
    x="Date",
    y="Rainfall",
    title=f"Rainfall Trend - {city_selected}",
    template="plotly_dark"
)

st.plotly_chart(fig_rain, use_container_width=True)


# TEMPERATURE FORECASTING


from prophet import Prophet
import plotly.graph_objects as go

st.subheader("📈 Temperature Forecasting")

# Forecast period
forecast_days = st.selectbox(
    "Select Forecast Period",
    [30, 60, 90]
)


# PREPARE DATA


forecast_df = city_df[["Date", "Temp_Max"]].copy()

forecast_df.columns = ["ds", "y"]

forecast_df = forecast_df.dropna()


# TRAIN MODEL


model = Prophet(
    yearly_seasonality=True,
    weekly_seasonality=False,
    daily_seasonality=False
)

model.fit(forecast_df)


# FUTURE DATES


future = model.make_future_dataframe(
    periods=forecast_days
)

forecast = model.predict(future)


# RECENT HISTORY + FUTURE ONLY


recent_history = forecast_df.tail(90)

future_forecast = forecast.tail(forecast_days)


# GRAPH


fig_forecast = go.Figure()

# Historical temperatures
fig_forecast.add_trace(
    go.Scatter(
        x=recent_history["ds"],
        y=recent_history["y"],
        mode="lines",
        name="Historical Temperature"
    )
)

# Forecasted temperatures
fig_forecast.add_trace(
    go.Scatter(
        x=future_forecast["ds"],
        y=future_forecast["yhat"],
        mode="lines",
        name="Forecasted Temperature",
        line=dict(color="cyan")
    )
)

# Upper confidence interval
fig_forecast.add_trace(
    go.Scatter(
        x=future_forecast["ds"],
        y=future_forecast["yhat_upper"],
        mode="lines",
        line=dict(width=0),
        showlegend=False
    )
)

# Lower confidence interval
fig_forecast.add_trace(
    go.Scatter(
        x=future_forecast["ds"],
        y=future_forecast["yhat_lower"],
        mode="lines",
        fill="tonexty",
        opacity=0.1,
        line=dict(width=0),
        name="Confidence Interval"
    )
)

# Layout
fig_forecast.update_layout(
    title=f"Future Temperature Forecast for {city_selected}",
    xaxis_title="Date",
    yaxis_title="Temperature (°C)",
    template="plotly_dark",
    height=600
)

# Show graph
st.plotly_chart(
    fig_forecast,
    use_container_width=True
)

future_avg = round(
    future_forecast["yhat"].mean(),
    2
)

st.metric(
    "Predicted Avg Temperature",
    f"{future_avg} °C"
)


# FORECAST TABLE


st.subheader("Forecast Data")

forecast_table = future_forecast[
    ["ds", "yhat", "yhat_lower", "yhat_upper"]
]

forecast_table.columns = [
    "Date",
    "Predicted Temp",
    "Lower Estimate",
    "Upper Estimate"
]

forecast_table["Date"] = forecast_table["Date"].dt.date
st.dataframe(forecast_table)


# RAINFALL FORECASTING


st.subheader("🌧️ Rainfall Forecasting")

# Prepare rainfall data

rain_df = city_df[["Date", "Rainfall"]].copy()



rain_df = rain_df.dropna()

rain_df.columns = ["ds", "y"]

rain_df = rain_df.dropna()

# Train rainfall model

rain_model = Prophet(
    yearly_seasonality=True,
    weekly_seasonality=False,
    daily_seasonality=False
)

rain_model.fit(rain_df)

# Create future dates

future_rain = rain_model.make_future_dataframe(
    periods=forecast_days
)

# Predict rainfall

rain_forecast = rain_model.predict(future_rain)

# Recent history

recent_rain = rain_df.tail(90)

future_rain_only = rain_forecast.tail(forecast_days)

future_rain_only["yhat_lower"] = (
    future_rain_only["yhat_lower"]
    .clip(lower=0)
)

future_rain_only["yhat"] = (
    future_rain_only["yhat"]
    .clip(lower=0)
)


# RAINFALL GRAPH


fig_rain = go.Figure()

# Historical rainfall

fig_rain.add_trace(
    go.Scatter(
        x=recent_rain["ds"],
        y=recent_rain["y"],
        mode="lines",
        name="Historical Rainfall"
    )
)

# Forecast rainfall

fig_rain.add_trace(
    go.Scatter(
        x=future_rain_only["ds"],
        y=future_rain_only["yhat"],
        mode="lines",
        name="Forecasted Rainfall",
        line=dict(color="cyan")
    )
)

# Upper interval

fig_rain.add_trace(
    go.Scatter(
        x=future_rain_only["ds"],
        y=future_rain_only["yhat_upper"],
        mode="lines",
        line=dict(width=0),
        showlegend=False
    )
)

# Lower interval

fig_rain.add_trace(
    go.Scatter(
        x=future_rain_only["ds"],
        y=future_rain_only["yhat_lower"],
        mode="lines",
        fill="tonexty",
        opacity=0.05,
        line=dict(width=0),
        name="Confidence Interval"
    )
)

# Layout

fig_rain.update_layout(
    title=f"Future Rainfall Forecast for {city_selected}",
    xaxis_title="Date",
    yaxis_title="Rainfall (mm)",
    template="plotly_dark",
    height=600
)

# Show graph

st.plotly_chart(
    fig_rain,
    use_container_width=True
)


# 🚨 RAINFALL ANOMALY DETECTION


st.markdown("## 🚨 Rainfall Anomaly Detection")

from sklearn.ensemble import IsolationForest

# PREPARE DATA
rain_df = city_df[["Date", "Rainfall"]].copy()

rain_df["Rainfall"] = rain_df["Rainfall"].fillna(0)

# TRAIN MODEL
model = IsolationForest(
    contamination=0.05,
    random_state=42
)

rain_df["Anomaly"] = model.fit_predict(
    rain_df[["Rainfall"]]
)

# LABELS
rain_df["Anomaly_Label"] = rain_df["Anomaly"].map({
    1: "Normal",
    -1: "Anomaly"
})

# VISUALIZATION
fig_anomaly = px.scatter(
    rain_df,
    x="Date",
    y="Rainfall",
    color="Anomaly_Label",
    color_discrete_map={
        "Normal": "blue",
        "Anomaly": "red"
    },
    title=f"Rainfall Anomaly Detection - {city_selected}"
)

st.plotly_chart(
    fig_anomaly,
    use_container_width=True
)

# SHOW ANOMALIES TABLE
st.markdown("### Extreme Rainfall Events")

anomalies = rain_df[
    rain_df["Anomaly_Label"] == "Anomaly"
]

anomalies["Date"] = anomalies["Date"].dt.date

st.dataframe(
    anomalies[["Date", "Rainfall"]],
    use_container_width=True
)

# EXPLANATION
st.info("""
Isolation Forest identifies unusual rainfall events
that differ significantly from normal climate patterns.

Red points represent potential extreme rainfall events
or abnormal weather conditions.
""")


# 🌡️ HEATWAVE DETECTION


st.markdown("## 🌡️ Heatwave Detection")

# HEAT INDEX SCORE
city_df["Heat_Index"] = (
    city_df["Temp_Max"]
    - (city_df["WindSpeed"] * 0.2)
    + (city_df["Rainfall"] * 0.05)
)

# DETECT HEATWAVE
city_df["Heatwave"] = (
    city_df["Heat_Index"].rolling(3).mean() > 35
)

# LABELS
city_df["Heatwave_Label"] = city_df["Heatwave"].map({
    True: "Heatwave",
    False: "Normal"
})

# VISUALIZATION
fig_heatwave = px.scatter(
    city_df,
    x="Date",
    y="Heat_Index",
    color="Heatwave_Label",
    color_discrete_map={
        "Normal": "blue",
        "Heatwave": "red"
    },
    title=f"Heatwave Detection - {city_selected}",
    template="plotly_dark"
)

fig_heatwave.update_layout(
    yaxis_title="Heat Index"
)

st.plotly_chart(
    fig_heatwave,
    use_container_width=True
)

# HEATWAVE TABLE
heatwave_days = city_df[
    city_df["Heatwave"] == True
]

heatwave_days["Date"] = (
    heatwave_days["Date"].dt.date
)

st.markdown("### Heatwave Events")

st.dataframe(
    heatwave_days[
        ["Date", "Temp_Max", "Heat_Index"]
    ],
    use_container_width=True
)

# EXPLANATION
st.info("""
Heatwave detection uses a derived heat index
based on temperature, rainfall, and wind speed.

This helps identify extreme heat conditions
more realistically across Indian climates.
""")
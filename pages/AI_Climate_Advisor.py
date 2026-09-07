import streamlit as st
import pandas as pd
from datetime import date

from plant_profiles import plant_profiles

st.markdown("""
<style>

.stMetric{
    background-color:#152238;
    padding:15px;
    border-radius:12px;
    border:1px solid #2d3e50;
}

div[data-testid="stMetric"]{
    background-color:#152238;
    padding:15px;
    border-radius:12px;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="ClimateWise AI Advisor",
    page_icon="🧠",
    layout="wide"
)

st.markdown("""
<div style="
background: linear-gradient(90deg,#0f2027,#203a43,#2c5364);
padding:20px;
border-radius:15px;
text-align:center;
">
<h2 style="color:white;">
🌍 Smart Climate Recommendations for Travel & Gardening
</h2>
</div>
""", unsafe_allow_html=True)


# -----------------------------
# LOAD DATA
# -----------------------------
try:
    df = pd.read_csv("cleaned_india_weather.csv")
except:
    st.error("Could not find cleaned_india_weather.csv")
    st.stop()

# -----------------------------
# FIND CITY COLUMN
# -----------------------------
city_col = None

for col in df.columns:
    if col.lower() in ["city", "location", "district"]:
        city_col = col
        break

if city_col:
    cities = sorted(df[city_col].dropna().unique())
else:
    cities = ["Bengaluru", "Mumbai", "Delhi", "Chennai"]

# -----------------------------
# SIDEBAR
# -----------------------------
option = st.sidebar.selectbox(
    "Choose Service",
    [
        "Travel Planner",
        "Terrace Gardener"
    ]
)

# =====================================================
# TRAVEL PLANNER
# =====================================================

if option == "Travel Planner":

    st.header("🌍 AI Travel Planner")

    city = st.selectbox("Destination", cities)

    city_data = df[df["City"] == city].copy()

    city_data["Date"] = pd.to_datetime(city_data["Date"])

    city_data["Month"] = city_data["Date"].dt.month_name()

    city_data = df[df["City"] == city]

    if not city_data.empty:

        latest = city_data.iloc[-1]

        temp_max = latest["Temp_Max"]
        rainfall = latest["Rainfall"]
        windspeed = latest["WindSpeed"]

        city_data = city_data.copy()

        city_data["Date"] = pd.to_datetime(city_data["Date"])

        city_data["Month"] = city_data["Date"].dt.month_name()

        monthly = city_data.groupby("Month").agg({
            "Temp_Max": "mean",
            "Rainfall": "mean",
            "WindSpeed": "mean"
        }).reset_index()

        if st.button("Generate Travel Advice"):

            travel_score = 100

            if temp_max > 35:
                travel_score -= 25

            if rainfall > 20:
                travel_score -= 35

            if windspeed > 25:
                travel_score -= 15

            travel_score = max(travel_score, 0)

            st.success("Analysis Complete")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Travel Score", f"{travel_score}/100")
                st.progress(travel_score/100)

            with col2:
                st.metric("Temperature", f"{temp_max:.1f} °C")

            with col3:
                st.metric("Rainfall", f"{rainfall:.1f} mm")
                if rainfall > 20:
                    risk = "🔴 High"

                elif rainfall > 10:
                    risk = "🟡 Medium"

                else:
                    risk = "🟢 Low"

                st.metric("Weather Risk", risk)

            # AI Recommendation

            if rainfall > 20:
                advice = """
                🌧 Heavy rainfall expected.

                Outdoor activities are not recommended.

                Carry umbrella and waterproof footwear.
                """

            elif temp_max > 35:
                advice = """
                ☀ Weather is hot.

                Stay hydrated and avoid afternoon travel.

                Carry sunscreen and water.
                """

            else:
                advice = """
                🌍 Pleasant travel conditions.

                Suitable for sightseeing and outdoor activities.

                Carry light clothing and a water bottle.
                """

            st.info(advice)

            # Smart Insight

            st.subheader("💡 ClimateWise Smart Insight")

            if rainfall > 20:
                st.warning(
                    "Heavy rainfall may disrupt travel plans."
                )

            elif temp_max > 35:
                st.warning(
                    "High temperatures expected. Plan outdoor activities during morning hours."
                )

            else:
                st.success(
                    "Weather conditions are favorable for travel."
                )

            st.subheader("🌟 Best Time To Visit")

            def calculate_travel_score(temp, rainfall, wind):

                score = 100

                # Temperature

                if temp < 0:
                    score -= 60

                elif temp < 10:
                    score -= 35

                elif temp < 18:
                    score -= 10

                elif temp > 35:
                    score -= 25

                # Rainfall

                if rainfall > 20:
                    score -= 20

                # Wind

                if wind > 25:
                    score -= 10

                return max(0, score)

            monthly["TravelScore"] = monthly.apply(
                lambda row: calculate_travel_score(
                    row["Temp_Max"],
                    row["Rainfall"],
                    row["WindSpeed"]
                ),
                axis=1
            )

            best_months = monthly.sort_values(
                "TravelScore",
                ascending=False
            ).head(3)

            for _, row in best_months.iterrows():

                st.success(
                    f"🌟 {row['Month']} : {int(row['TravelScore'])}/100"
                )

            st.subheader("📅 ClimateWise Travel Calendar")

            calendar_data = []

            for _, row in monthly.iterrows():

                score = int(row["TravelScore"])

                if score >= 90:
                    rating = "🟢 Excellent"

                elif score >= 75:
                    rating = "🟡 Good"

                else:
                    rating = "🔴 Difficult"

                calendar_data.append({
                    "Month": row["Month"],
                    "Avg Temp (°C)": round(row["Temp_Max"], 1),
                    "Travel Score": score,
                    "Rating": rating
                })

            calendar_df = pd.DataFrame(calendar_data)
            month_order = [
                "January", "February", "March", "April",
                "May", "June", "July", "August",
                "September", "October", "November", "December"
            ]

            calendar_df["Month"] = pd.Categorical(
                calendar_df["Month"],
                categories=month_order,
                ordered=True
            )

            calendar_df = calendar_df.sort_values("Month")

            with st.expander("📅 View Annual Travel Calendar"):
                st.table(calendar_df)

# =====================================================
# TERRACE GARDENER
# =====================================================
elif option == "Terrace Gardener":

    st.header("🌱 AI Terrace Gardening Assistant")

    city = st.selectbox("City", cities)

    plant = st.selectbox(
    "Plant Type",
    list(plant_profiles.keys())
  )

    city_data = df[df["City"] == city]

    if not city_data.empty:

        latest = city_data.iloc[-1]

        temp_max = latest["Temp_Max"]
        rainfall = latest["Rainfall"]
        windspeed = latest["WindSpeed"]

        if st.button("Generate Gardening Advice"):

            plant_info = plant_profiles[plant]

            min_temp = plant_info["min_temp"]
            max_temp = plant_info["max_temp"]

            if min_temp <= temp_max <= max_temp:
                plant_status = f"✅ {plant} is suitable for growing in {city}"
            else:
                plant_status = f"❌ {plant} is not ideal for growing in {city}"

            plant_score = 100

            if temp_max < min_temp:
                plant_score -= 25

            if temp_max > max_temp:
                plant_score -= 25

            if rainfall > 20:
                plant_score -= 10

            if windspeed > 25:
                plant_score -= 10

            plant_score = max(0, min(100, plant_score))

            st.success("Analysis Complete")

            st.info(plant_status)

            col1, col2, col3 = st.columns(3)

            with col1:
                    st.metric("Plant Health Score", f"{plant_score}/100")

            with col2:
                    st.metric("Temperature", f"{temp_max:.1f} °C")

            with col3:
                    st.metric("Rainfall", f"{rainfall:.1f} mm")

            st.progress(plant_score / 100)

                # Watering Advice

            if rainfall > 10:
                    watering = "🚫 Do NOT water today"
            elif temp_max > 35:
                    watering = "💧 Water twice today"
            else:
                    watering = "✅ Normal watering schedule"

            st.subheader("💧 Watering Recommendation")
            st.info(watering)

                # Heat Stress

            if temp_max > 38:
                    heat_risk = "🔴 High"
            elif temp_max > 32:
                    heat_risk = "🟡 Medium"
            else:
                    heat_risk = "🟢 Low"

            st.metric("Heat Stress Risk", heat_risk)

                # AI Advice

            st.subheader("🤖 ClimateWise Gardening Insight")

            if plant_score >= 90:
                recommendation = """
                ✅ Excellent growing conditions

                • Continue regular watering
                • Monitor growth weekly
                • Apply compost every 2-3 weeks
                """

            elif plant_score >= 75:
                recommendation = """
                ⚠ Moderate growing conditions

                • Monitor soil moisture regularly
                • Protect plants during extreme weather
                • Check leaves for stress symptoms
                """

            else:
                recommendation = """
                ❌ Poor growing conditions

                • This plant may struggle in the current climate
                • Consider growing climate-suitable alternatives
                • Use shade nets or greenhouse protection
                """

            advice = f"""
            Plant: {plant}

            Temperature: {temp_max:.1f}°C
            Rainfall: {rainfall:.1f} mm

            Recommendation:

            {recommendation}
            """

            st.info(advice)

            st.subheader("🌱 Suitable Plants For This City")

            recommended = []

            for p, details in plant_profiles.items():

                if details["min_temp"] <= temp_max <= details["max_temp"]:
                    recommended.append(p)

            if recommended:

                col1, col2 = st.columns(2)

                for i, plant_name in enumerate(recommended[:10]):
                    if i % 2 == 0:
                        col1.success(f" {plant_name}")
                    else:
                        col2.success(f" {plant_name}")
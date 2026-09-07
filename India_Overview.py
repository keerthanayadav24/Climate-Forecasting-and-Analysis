import streamlit as st
import pandas as pd
import plotly.express as px
from prophet import Prophet
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score



st.set_page_config(
    page_title="India Overview",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>

/* Sidebar width */
[data-testid="stSidebar"] {
    background-color: #111827;
}

/* Sidebar text */
[data-testid="stSidebar"] * {
    color: white;
}

/* Improve navigation spacing */
section[data-testid="stSidebarNav"] {
    padding-top: 1rem;
}

/* Navigation buttons */
section[data-testid="stSidebarNav"] ul {
    gap: 10px;
}

/* Navigation links */
section[data-testid="stSidebarNav"] a {
    background-color: #1f2937;
    border-radius: 10px;
    padding: 10px;
    margin-bottom: 8px;
}

/* Selected page */
section[data-testid="stSidebarNav"] a:hover {
    background-color: #374151;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# PAGE CONFIG


st.set_page_config(
    page_title="India Climate Analytics",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# LOAD DATA


@st.cache_data
def load_data():
    df = pd.read_csv("cleaned_india_weather.csv")
    df = df.round(2)
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.month
    return df

df = load_data()



# MAIN TITLE


st.title("🇮🇳 India Climate Intelligence Dashboard")

st.markdown("""
Climate analytics platform for monitoring temperature,
rainfall, wind patterns, and climate insights across India.
""")


# KPI CARDS


avg_temp = round(df["Temp_Max"].mean(), 2)
avg_rain = round(df["Rainfall"].mean(), 2)
avg_wind = round(df["WindSpeed"].mean(), 2)

states = df["State_UT"].nunique()
cities = df["City"].nunique()

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Avg Temp", f"{avg_temp} °C")
col2.metric("Avg Rainfall", f"{avg_rain} mm")
col3.metric("Avg Wind", f"{avg_wind} km/h")
col4.metric("States/UTs", states)
col5.metric("Cities", cities)


# TEMPERATURE TREND


st.subheader("📈 India Temperature Trend")

india_temp = (
    df.groupby("Date")["Temp_Max"]
    .mean()
    .reset_index()
)

fig_temp = px.line(
    india_temp,
    x="Date",
    y="Temp_Max",
    template="plotly_dark",
    title="Average Temperature Trend Across India"
)

st.plotly_chart(fig_temp, use_container_width=True)


# SUMMER TEMPERATURE ANALYSIS


st.markdown("## 🔥 Top 10 Warmest States During Summer")

# Summer months: March, April, May
summer_df = df[
    df["Month"].isin([3, 4, 5])
]

hottest_states = (
    summer_df.groupby("State_UT")["Temp_Max"]
    .mean()
    .reset_index()
)

hottest_states = hottest_states.sort_values(
    by="Temp_Max",
    ascending=True
).tail(10)

fig_hot = px.bar(
    hottest_states,
    x="Temp_Max",
    y="State_UT",
    orientation='h',
    color="Temp_Max",
    text_auto=".2f",
    title="🔥 Top 10 Warmest Indian States (Summer)",
    labels={
        "Temp_Max": "Average Max Temperature (°C)",
        "State_UT": "State"
    },
    template="plotly_dark",
    height=500
)

st.plotly_chart(
    fig_hot,
    use_container_width=True
)


# MONSOON RAINFALL ANALYSIS


st.markdown("## 🌧️ States With Highest Monsoon Rainfall")

# MONSOON MONTHS
monsoon_df = df[
    df["Month"].isin([6, 7, 8, 9])
]

# TOTAL MONSOON RAINFALL
rain_states = (
    monsoon_df.groupby("State_UT")["Rainfall"]
    .median()
    .reset_index()
)

# SORT
rain_states = rain_states.sort_values(
    by="Rainfall",
    ascending=True
).tail(10)

# CHART
fig_rain = px.bar(
    rain_states,
    x="Rainfall",
    y="State_UT",
    orientation='h',
    color="Rainfall",
    text_auto=".2f",
    title="🌧️ Highest Monsoon Rainfall States",
    labels={
        "Rainfall": "Total Monsoon Rainfall (mm)",
        "State_UT": "State"
    },
    template="plotly_dark",
    height=500
)

st.plotly_chart(
    fig_rain,
    use_container_width=True
)


# CITY COMPARISON


st.subheader("🏙 City Climate Comparison")

comparison_df = (
    df.groupby("City")[["Temp_Max", "Rainfall"]]
    .mean()
    .reset_index()
)

fig_compare = px.scatter(
    comparison_df,
    x="Temp_Max",
    y="Rainfall",
    size="Rainfall",
    color="Temp_Max",
    hover_name="City",
    template="plotly_dark",
    title="Temperature vs Rainfall Across Cities"
)

st.plotly_chart(fig_compare, use_container_width=True)


# CLIMATE CLUSTERING USING K-MEANS


st.markdown("---")
st.header("🧠 Climate Zone Clustering")

st.info("""
This clustering model groups Indian cities based on:

• Temperature  
• Rainfall  
• Wind Speed  
• Temperature Range  
• Rainfall Variability  

K-Means clustering identifies cities with similar climate characteristics
using unsupervised machine learning.
""")


# PREPARE CLUSTER DATA


cluster_df = df.groupby("City")[[
    "Temp_Max",
    "Temp_Min",
    "Rainfall",
    "WindSpeed"
]].mean().reset_index()


# TEMPERATURE RANGE


cluster_df["Temp_Range"] = (
    cluster_df["Temp_Max"]
    - cluster_df["Temp_Min"]
)


# RAINFALL VARIABILITY


rainfall_std = df.groupby("City")[
    "Rainfall"
].std().reset_index()

rainfall_std.columns = [
    "City",
    "Rainfall_Variability"
]

cluster_df = cluster_df.merge(
    rainfall_std,
    on="City"
)


# FEATURES

features = cluster_df[[
    "Temp_Max",
    "Temp_Min",
    "Rainfall",
    "WindSpeed",
    "Temp_Range",
    "Rainfall_Variability"
]]


# FEATURE SCALING


scaler = StandardScaler()

scaled_features = scaler.fit_transform(
    features
)


# FIND BEST K USING SILHOUETTE SCORE


scores = []

for k in range(2, 8):

    km = KMeans(
        n_clusters=k,
        random_state=42
    )

    labels = km.fit_predict(
        scaled_features
    )

    score = silhouette_score(
        scaled_features,
        labels
    )

    scores.append(score)

best_k = scores.index(
    max(scores)
) + 2

st.success(
    f"Optimal Number of Climate Clusters: {best_k}"
)


# FINAL KMEANS MODEL


kmeans = KMeans(
    n_clusters=best_k,
    random_state=42
)

cluster_df["Cluster"] = kmeans.fit_predict(
    scaled_features
)


# CLUSTER NAMES


cluster_names = {
    0: "Hot & Dry",
    1: "Humid & Rainy",
    2: "Moderate Climate"
}

cluster_df["Climate_Type"] = cluster_df["Cluster"].map(cluster_names)


# SHOW DATAFRAME


st.subheader("City Climate Categories")

st.dataframe(
    cluster_df[[
        "City",
        "Climate_Type",
        "Temp_Max",
        "Temp_Min",
        "Rainfall",
        "WindSpeed",
        "Temp_Range",
        "Rainfall_Variability"
    ]]
)


# CLUSTER VISUALIZATION


fig_cluster = px.scatter(
    cluster_df,

    x="Temp_Max",
    y="Rainfall",

    color="Climate_Type",

    size="WindSpeed",
    size_max=25,

    hover_name="City",

    hover_data=[
        "Temp_Max",
        "Temp_Min",
        "Rainfall",
        "WindSpeed",
        "Temp_Range",
        "Rainfall_Variability"
    ],

    title="Indian City Climate Clusters Using K-Means",

    labels={
        "Temp_Max": "Average Maximum Temperature (°C)",
        "Rainfall": "Average Rainfall (mm)"
    },

    template="plotly_dark"
)

st.plotly_chart(
    fig_cluster,
    use_container_width=True
)


# INSIGHTS


st.markdown("""
### 📌 Climate Cluster Insights

• Cities with high temperatures and low rainfall form warmer climate zones.

• High rainfall regions represent humid or coastal climatic conditions.

• Moderate climate zones indicate balanced temperature and rainfall patterns.

• K-Means clustering automatically groups cities with similar climate behavior using unsupervised learning.
""")
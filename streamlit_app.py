import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

DB_FILE = "data/weather.db"
TIME_ORDER = ["night", "morning", "afternoon", "evening"]
# One fixed color per time of day, used in every chart
TIME_COLORS = {
    "night": "#1f3b73",      # dark navy
    "morning": "#36a614",    # green
    "afternoon": "#e8702a",  # orange
    "evening": "#7b4fa0",    # purple
}
CONTINENT_NAMES = {
    "africa": "Africa",
    "asia": "Asia",
    "australasia": "Australasia",
    "europe": "Europe",
    "namerica": "North America",
    "samerica": "South America",
}


# ---------- Load the data ----------
def load_data():
    """Read the cleaned weather table from the SQLite database."""
    with sqlite3.connect(DB_FILE) as conn:
        df = pd.read_sql_query("SELECT * FROM clean_weather", conn)
    conn.close()
    df["continent"] = df["continent"].map(CONTINENT_NAMES)
    return df


df = load_data()

# ---------- Page title and instructions ----------
st.set_page_config(page_title="World Weather by Time of Day", page_icon="🌍", layout="wide")
st.title("How does temperature relate to the local time of day?")
st.markdown(
    "Current weather for 606 world cities, scraped from timeanddate.com on Dec 3, 2026. "
    "Every city was scraped at the same moment, so each city is at a different local time of day."
)
st.markdown("**How to use:** pick continents and a temperature range in the sidebar. All charts update to match.")

# ---------- Key findings (based on all 606 cities) ----------
st.info(
    "**Key findings**\n\n"
    "- Within a continent, temperature mostly follows the daily cycle: "
    "4 of 6 continents are warmer in the afternoon and cooler toward evening and night (chart 3).\n"
    "- Comparing all cities at once is misleading, because each time of day is mostly one part of the world (chart 1).\n"
    "- This is one snapshot, so each time-of-day group holds different cities. "
    "Scraping the same cities at several times would give a cleaner answer."
)

# ---------- Sidebar filters ----------
st.sidebar.header("Filter Options")
all_continents = sorted(df["continent"].unique())
selected_continents = st.sidebar.multiselect("Continents", all_continents, default=all_continents)

min_temp = int(df["temperature"].min())
max_temp = int(df["temperature"].max())
temp_range = st.sidebar.slider("Temperature range (°F)", min_temp, max_temp, (min_temp, max_temp))

# Keep only the rows that match the sidebar choices
filtered_df = df[
    (df["continent"].isin(selected_continents))
    & (df["temperature"] >= temp_range[0])
    & (df["temperature"] <= temp_range[1])
]

if filtered_df.empty:
    st.warning("No cities match these filters. Try selecting more continents or widening the temperature range.")
    st.stop()

# ---------- Key numbers ----------
warmest = filtered_df.sort_values("temperature", ascending=False).iloc[0]
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Cities shown", len(filtered_df))
with col2:
    st.metric("Average temperature", f"{filtered_df['temperature'].mean():.1f} °F")
with col3:
    st.metric("Warmest city", f"{warmest['city']}, {warmest['temperature']:.0f} °F")

# ---------- Chart 1: average temperature by time of day ----------
st.subheader("1. Average temperature by time of day")
by_time = filtered_df.groupby("time_of_day")["temperature"].mean().round(1).reset_index()
chart1 = px.bar(
    by_time,
    x="time_of_day",
    y="temperature",
    color="time_of_day",
    color_discrete_map=TIME_COLORS,
    category_orders={"time_of_day": TIME_ORDER},
    labels={"time_of_day": "Local time of day", "temperature": "Average temperature (°F)"},
    text="temperature",
)
chart1.update_layout(showlegend=False)  # the x-axis already names each bar
st.plotly_chart(chart1)
st.caption(
    "Careful: with all continents selected, each time-of-day group is mostly one part of the world, "
    "so this chart mixes time of day with geography. Pick a single continent to compare fairly."
)

# ---------- Chart 2: every city by local hour ----------
st.subheader("2. Temperature by local hour, one dot per city")
chart2 = px.scatter(
    filtered_df,
    x="local_hour",
    y="temperature",
    color="continent",
    color_discrete_sequence=px.colors.qualitative.Bold,  # 6 clearly different colors
    hover_name="city",
    labels={"local_hour": "Local hour (0-23)", "temperature": "Temperature (°F)", "continent": "Continent"},
)
st.plotly_chart(chart2)
st.caption("Hover over a dot to see the city. Each vertical band of dots is a group of cities sharing a time zone.")

# ---------- Chart 3: time of day within each continent ----------
st.subheader("3. Time of day compared within each continent")
by_continent = (
    filtered_df.groupby(["continent", "time_of_day"])["temperature"]
    .agg(["mean", "count"])
    .round(1)
    .reset_index()
)
by_continent = by_continent[by_continent["count"] >= 5]  # drop groups too small to trust
chart3 = px.bar(
    by_continent,
    x="continent",
    y="mean",
    color="time_of_day",
    barmode="group",
    color_discrete_map=TIME_COLORS,
    category_orders={"time_of_day": TIME_ORDER},
    labels={"continent": "Continent", "mean": "Average temperature (°F)", "time_of_day": "Time of day"},
    hover_data=["count"],
)
st.plotly_chart(chart3)
st.caption(
    "Comparing within one continent removes most of the geography effect. "
    "Groups with fewer than 5 cities are hidden."
)

# ---------- Data table ----------
with st.expander("Show the filtered data"):
    st.dataframe(filtered_df[["city", "continent", "condition", "temperature", "wind", "local_time", "time_of_day"]])

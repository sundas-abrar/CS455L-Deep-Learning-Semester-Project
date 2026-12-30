from datetime import timedelta
import pandas as pd
import plotly.express as px
import streamlit as st
from utils import openmeteo as om
from utils.config import CITIES, TARGET
from utils.ui import card, category, data, download, show


@st.cache_data(ttl=3600, show_spinner="Fetching recent CAMS values…")
def recent_all(coords, end):
    rows = []
    for city, (lat, lon) in coords.items():
        s = om.daily_pm25(lat, lon, end - timedelta(days=13), end).dropna()
        rows += [{"city": city, "date": d, TARGET: v} for d, v in s.items()]
    return pd.DataFrame(rows)


def render():
    st.title("Command Centre")
    df = data()
    coords = {c: g[["latitude_deg", "longitude_deg"]].iloc[0].tolist() for c, g in df.groupby("city")}
    a, b = st.columns(2)
    city = a.selectbox("City", CITIES, index=CITIES.index("Lahore"))
    source = b.radio("Data", ["Research dataset", "Recent (Open-Meteo)"], horizontal=True)
    frame = df
    if source.startswith("Recent"):
        try:
            frame = recent_all(coords, om.pkt_today() - timedelta(days=1))
        except om.DataError as e:
            st.error(str(e))
            return
    frame = frame.dropna(subset=[TARGET])
    s = frame[frame.city == city].sort_values("date")
    if s.empty:
        st.warning("No values available for this city.")
        return
    last = s.iloc[-1]
    day = frame[frame.date == last.date].sort_values(TARGET, ascending=False).reset_index(drop=True)
    value, week = last[TARGET], s[TARGET].tail(7).mean()
    cols = st.columns(4)
    card(cols[0], f"PM2.5 on {last.date:%d %b %Y}", f"{value:.1f}", category(value)[2])
    card(cols[1], "7-day average", f"{week:.1f}")
    card(cols[2], "Against 7-day average", f"{value - week:+.1f}")
    card(cols[3], "Rank that day (1 = highest)", f"{day.index[day.city == city][0] + 1} of {len(day)}")
    day["lat"] = day.city.map(lambda c: coords[c][0])
    day["lon"] = day.city.map(lambda c: coords[c][1])
    left, right = st.columns(2)
    with left:
        show(px.scatter_map(day, lat="lat", lon="lon", size=TARGET, color=TARGET, hover_name="city",
                            color_continuous_scale="YlOrRd", zoom=4, center={"lat": 30, "lon": 70},
                            map_style="carto-darkmatter", title="City map"))
    with right:
        show(px.bar(day, x=TARGET, y="city", orientation="h", title="City ranking",
                    color_discrete_sequence=["#F4A261"]).update_yaxes(autorange="reversed"))
    show(px.area(s.tail(60), x="date", y=TARGET, title=f"{city}: recent trend (µg/m³)"))
    st.caption(f"Source: {source}. Latest date shown: {last.date:%d %b %Y}.")
    download(s, "city_trend.csv")

import plotly.express as px
import streamlit as st
from utils.config import CITIES, TARGET
from utils.ui import card, category, data, download, show


def render():
    st.title("Historical Analysis")
    df = data()
    coords = {c: g[["latitude_deg", "longitude_deg"]].iloc[0].tolist() for c, g in df.groupby("city")}
    city = st.selectbox("City", CITIES, index=CITIES.index("Lahore"))
    frame = df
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
    show(px.area(s.tail(60), x="date", y=TARGET, title=f"{city}: last 60 days of the dataset (µg/m³)"))
    st.caption(f"Source: research dataset. Latest date shown: {last.date:%d %b %Y}.")
    download(s, "city_trend.csv")

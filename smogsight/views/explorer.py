import plotly.express as px
import streamlit as st
from utils.config import CITIES, TARGET
from utils.ui import data, download, show

SEASON = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring", 5: "Spring",
          6: "Summer", 7: "Summer", 8: "Summer", 9: "Autumn", 10: "Autumn", 11: "Autumn"}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def render():
    st.title("City & Season Explorer")
    df = data().dropna(subset=[TARGET]).copy()
    df["month"] = df.date.dt.month
    df["season"] = df.month.map(SEASON)
    cities = st.multiselect("Compare up to three cities", CITIES, ["Lahore", "Karachi"], max_selections=3)
    if cities:
        s = df[df.city.isin(cities)]
        weekly = s.groupby(["city", s.date.dt.to_period("W").dt.start_time])[TARGET].mean().reset_index()
        show(px.line(weekly, x="date", y=TARGET, color="city", title="Weekly mean PM2.5 (µg/m³)"))
        monthly = s.groupby(["city", "month"], as_index=False)[TARGET].mean()
        season = s.groupby(["city", "season"], as_index=False)[TARGET].mean()
        a, b = st.columns(2)
        with a:
            show(px.line(monthly, x="month", y=TARGET, color="city", markers=True, title="Monthly pattern"))
        with b:
            show(px.bar(season, x="season", y=TARGET, color="city", barmode="group", title="Seasons",
                        category_orders={"season": ["Winter", "Spring", "Summer", "Autumn"]}))
        download(s[["city", "date", TARGET]], "city_comparison.csv")
    heat = df.pivot_table(index="city", columns="month", values=TARGET)
    heat.columns = MONTHS
    show(px.imshow(heat.round(1), color_continuous_scale="YlOrRd", text_auto=".0f", aspect="auto",
                   title="Mean PM2.5 by month and city"), 480)
    st.caption("Islamabad and Rawalpindi have identical PM2.5 series in this dataset.")
    download(heat.reset_index(), "month_city_heatmap.csv")

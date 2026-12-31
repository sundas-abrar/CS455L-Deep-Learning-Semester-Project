from datetime import datetime, timedelta, timezone
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from utils import openmeteo as om
from utils.config import CITIES, MODEL_DIR, SEEDS, TARGET, WEATHER
from utils.predict import predict_pm25
from utils.ui import card, category, data, download, gauge, show


def models_ready():
    need = [f"GRU_with_season_seed{s}.keras" for s in SEEDS] + ["preprocessing_config.json"]
    missing = [n for n in need if not (MODEL_DIR / n).exists()]
    if missing:
        st.error("Missing from models/: " + ", ".join(missing))
    return not missing


@st.cache_data(ttl=3600, show_spinner="Fetching Open-Meteo data…")
def fetch(lat, lon, end, target):
    days = om.window_until(lat, lon, end)
    reference = om.daily_pm25(lat, lon, target, target)
    stamp = datetime.now(timezone(timedelta(hours=5))).strftime("%d %b %Y %H:%M PKT")
    return days, (float(reference.iloc[0]) if len(reference.dropna()) else None), stamp


def result(city, target, model, pred, days):
    _, name, color, advice = category(pred)
    left, right = st.columns([3, 2])
    with left:
        gauge(pred, "Predicted PM2.5")
    card(right, f"{city} · {target:%d %b %Y} · {model}", name, color)
    right.write(f"**Precaution:** {advice}")
    right.caption("Guide based on US EPA PM2.5 bands. Not medical advice.")
    fig = go.Figure(go.Scatter(x=days.date, y=days[TARGET], name="Input days", mode="lines+markers"))
    fig.add_scatter(x=[target], y=[pred], name="Prediction", mode="markers", marker={"size": 16, "symbol": "star"})
    show(fig.update_layout(title="Recent trend (µg/m³)"))
    st.dataframe(days[["date", TARGET] + WEATHER], hide_index=True, width="stretch")
    out = days[["date", TARGET] + WEATHER].assign(city=city, target_date=target, model=model,
                                                  predicted_pm25=round(pred, 2))
    download(out, "prediction.csv")


def fresh(df, city):
    st.caption("Only GRU with season has saved models, so it is used here (mean of three seeds).")
    target = pd.Timestamp(om.pkt_today())
    end = target.date() - timedelta(days=1)          # last completed day
    st.markdown(f"**Today's forecast: {target:%d %b %Y}** (from the 7 completed days before it)")
    if st.button("Generate forecast", type="primary") and models_ready():
        lat, lon = df[df.city == city][["latitude_deg", "longitude_deg"]].iloc[0]
        try:
            days, reference, stamp = fetch(float(lat), float(lon), end, target.date())
            pred = predict_pm25(days, city)
        except (om.DataError, ValueError, KeyError) as e:
            st.error(f"No forecast produced. {e}")
            return
        result(city, target, "GRU with season", pred, days)


def render():
    st.title("Forecast Studio")
    city = st.selectbox("City", CITIES, index=CITIES.index("Lahore"))
    fresh(data(), city)

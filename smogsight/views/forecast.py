from datetime import datetime, timedelta, timezone
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from utils import openmeteo as om
from utils.config import CITIES, MODEL_DIR, SEEDS, TARGET, WEATHER
from utils.preprocessing import history_window
from utils.predict import predict_pm25
from utils.ui import card, category, data, download, gauge, original_predictions, show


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


def result(city, target, model, pred, days, actual=None):
    _, name, color, advice = category(pred)
    left, right = st.columns([3, 2])
    with left:
        gauge(pred, "Predicted PM2.5")
    card(right, f"{city} · {target:%d %b %Y} · {model}", name, color)
    right.write(f"**Precaution:** {advice}")
    right.caption("Guide based on US EPA PM2.5 bands. Not medical advice.")
    if actual is not None:
        card(right, "CAMS value and error", f"{actual:.1f}  ({pred - actual:+.1f})")
    fig = go.Figure(go.Scatter(x=days.date, y=days[TARGET], name="Input days", mode="lines+markers"))
    fig.add_scatter(x=[target], y=[pred], name="Prediction", mode="markers", marker={"size": 16, "symbol": "star"})
    if actual is not None:
        fig.add_scatter(x=[target], y=[actual], name="CAMS value", mode="markers", marker={"size": 12})
    show(fig.update_layout(title="Recent trend (µg/m³)"))
    st.dataframe(days[["date", TARGET] + WEATHER], hide_index=True, width="stretch")
    out = days[["date", TARGET] + WEATHER].assign(city=city, target_date=target, model=model,
                                                  predicted_pm25=round(pred, 2), cams_value=actual)
    download(out, "prediction.csv")


def historical(df, city):
    choice = st.selectbox("Model", ["GRU with season (saved model)", "GRU without season",
                                    "LSTM with season", "LSTM without season"])
    live = choice.startswith("GRU with season")
    if live:
        first, last = df.date.min() + pd.Timedelta(days=7), df.date.max()
    else:
        name, _, season = choice.partition(" ")
        saved = original_predictions(name, "without_season" if "without" in season else "with_season")
        first, last = saved.date.min(), saved.date.max()
        st.info("No saved weights for this model, so its original research predictions are shown.")
    picked = st.date_input("Target date", last, min_value=first, max_value=last)
    target = pd.Timestamp(picked)
    days = history_window(df, city, target)
    row = df[(df.city == city) & (df.date == target)][TARGET]
    actual = float(row.iloc[0]) if len(row.dropna()) else None
    split = ("Training" if target <= pd.Timestamp("2024-12-22") else
             "Validation" if target <= pd.Timestamp("2025-06-27") else "Test")
    st.markdown(f"**Data split: {split}**")
    if split == "Training":
        st.warning("The model learned from this period, so this is not evidence of accuracy.")
    try:
        if live:
            if not models_ready():
                return
            pred = predict_pm25(days, city)
        else:
            pred = float(saved[(saved.city == city) & (saved.date == target)].predicted.iloc[0])
    except (ValueError, IndexError):
        st.error("This date cannot be predicted: the 7 previous days are incomplete.")
        return
    result(city, target, choice.replace(" (saved model)", ""), pred, days, actual)


def fresh(df, city):
    st.caption("Only GRU with season has saved models, so it is used here (mean of three seeds).")
    today = om.pkt_today()
    mode = st.radio("Forecast for", ["Today (from 7 completed days)", "Tomorrow (provisional)"], horizontal=True)
    provisional = mode.startswith("Tomorrow")
    end = today if provisional else today - timedelta(days=1)
    target = pd.Timestamp(end + timedelta(days=1))
    if st.button("Generate forecast", type="primary") and models_ready():
        lat, lon = df[df.city == city][["latitude_deg", "longitude_deg"]].iloc[0]
        try:
            days, reference, stamp = fetch(float(lat), float(lon), end, target.date())
            pred = predict_pm25(days, city)
        except (om.DataError, ValueError, KeyError) as e:
            st.error(f"No forecast produced. {e}")
            return
        if provisional:
            st.warning("Provisional: today is not finished, so part of the input is itself a forecast.")
        result(city, target, "GRU with season", pred, days)
        if reference is not None:
            st.info(f"CAMS's own estimate for {target:%d %b}: {reference:.1f} µg/m³ (also a model, not a measurement).")
        st.caption(f"Fetched {stamp} from Open-Meteo. Weather comes from forecast models, while training used "
                   "archive weather, so accuracy on live input is not yet verified.")


def render():
    st.title("Forecast Studio")
    df = data()
    a, b = st.columns(2)
    mode = a.radio("Mode", ["Historical Prediction", "Fresh Forecast"], horizontal=True)
    city = b.selectbox("City", CITIES, index=CITIES.index("Lahore"))
    (historical if mode.startswith("Historical") else fresh)(df, city)

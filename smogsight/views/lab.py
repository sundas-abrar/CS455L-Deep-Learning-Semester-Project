import pandas as pd
import plotly.express as px
import streamlit as st
from utils.config import CITIES
from utils.ui import RESULTS, card, download, original_predictions, show


def render():
    st.title("Model Lab")
    st.caption("Original research results. GRU with season is the selected model (chosen on validation).")
    runs = pd.read_csv(RESULTS / "per_run_test_results.csv")
    table = runs.groupby(["model", "config"], as_index=False)[["MAE", "RMSE", "R2", "macro_R2"]].mean()
    tabs = st.tabs(["Metrics", "Actual vs predicted", "Time Machine", "Hardest days", "Configuration"])
    with tabs[0]:
        st.dataframe(table.round(3), hide_index=True, width="stretch")
        metric = st.radio("Metric", ["MAE", "RMSE", "R2"], horizontal=True)
        show(px.bar(table[table.model != "Persistence"], x="model", y=metric, color="config",
                    barmode="group", title=f"Seasonal vs non-seasonal: test {metric}", text_auto=".3f"))
        st.write("Seasonal features changed test MAE by −0.57% (LSTM) and −0.02% (GRU), below the 2% target.")
        st.dataframe(pd.read_csv(RESULTS / "success_scorecard.csv"), hide_index=True)
        download(table, "model_metrics.csv")
    a, b, c = st.columns(3)
    model = a.selectbox("Model", ["GRU", "LSTM"])
    config = b.selectbox("Features", ["with_season", "without_season"])
    city = c.selectbox("City", CITIES, index=CITIES.index("Lahore"))
    preds = original_predictions(model, config)
    s = preds[(preds.city == city) & (preds.split == "test")].sort_values("date").reset_index(drop=True)
    s["abs_error"] = (s.predicted - s.actual).abs()
    with tabs[1]:
        show(px.line(s, x="date", y=["actual", "predicted"], title=f"{city}: test period"))
        show(px.bar(s, x="date", y="abs_error", title="Absolute error"), 250)
        download(s, "test_predictions.csv")
    with tabs[2]:
        i = st.slider("Test day", 0, len(s) - 1, 30)
        row = s.iloc[i]
        cols = st.columns(4)
        card(cols[0], "Date", f"{row.date:%d %b %Y}")
        card(cols[1], "Predicted", f"{row.predicted:.1f}", "#F4A261")
        card(cols[2], "CAMS value", f"{row.actual:.1f}", "#7CFFB2")
        card(cols[3], "Error", f"{row.predicted - row.actual:+.1f}")
        show(px.line(s.iloc[max(0, i - 30):i + 1], x="date", y=["actual", "predicted"], markers=True))
    with tabs[3]:
        worst = s.nlargest(10, "abs_error")[["date", "actual", "predicted", "abs_error"]]
        st.dataframe(worst.round(1), hide_index=True, width="stretch")
        download(worst, "hardest_days.csv")
    with tabs[4]:
        st.write("7-day window · 32 units · Dropout 0.2 · Dense(1) · Adam 0.001 · MSE · batch 32 · "
                 "up to 50 epochs · early stopping patience 5 · seeds 42, 123, 2026")
        st.dataframe(pd.read_csv(RESULTS / "run_log.csv"), hide_index=True)
        st.write("The three GRU seasonal models used for forecasting were retrained with the original "
                 "configuration and reproduced the original predictions in Colab.")

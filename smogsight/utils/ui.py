import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from .config import *
from .preprocessing import load_dataset

COLORS = ["#F4A261", "#7CFFB2", "#E9C46A", "#E76F51", "#8AB4F8"]
RESULTS = ROOT / "results"
BANDS = [(9, "Good", "#7CFFB2", "Normal outdoor activity."),
         (35.4, "Moderate", "#E9C46A", "Sensitive people should watch for symptoms."),
         (55.4, "Unhealthy for sensitive groups", "#F4A261", "Sensitive people should reduce long outdoor exertion."),
         (125.4, "Unhealthy", "#E76F51", "Everyone should reduce long outdoor exertion."),
         (225.4, "Very unhealthy", "#C05299", "Limit time outdoors."),
         (10_000, "Hazardous", "#9B2226", "Stay indoors where possible.")]
CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@500;700&display=swap');
html,body,p,label{font-family:'Inter',sans-serif}
h1,h2,h3{font-family:'Space Grotesk',sans-serif!important}
.card{background:#1A1F24;border:1px solid #2C343C;border-radius:16px;padding:18px 20px;margin-bottom:12px;box-shadow:0 8px 24px #0006;transition:.25s}
.card:hover{transform:translateY(-2px);border-color:#F4A261}
.card small{color:#9AA5AD}.card b{display:block;font:700 1.8rem 'Space Grotesk';margin-top:4px}
.hero{padding:64px 40px;border-radius:24px;border:1px solid #2C343C;margin-bottom:18px;
background:radial-gradient(ellipse at 20% 30%,#F4A26140,transparent 55%),radial-gradient(ellipse at 80% 60%,#7CFFB225,transparent 50%),radial-gradient(ellipse at 55% 90%,#8a8f9940,transparent 60%),#14181c;
background-size:140% 140%;animation:haze 18s ease-in-out infinite alternate}
.hero h1{font-size:4rem;margin:0}@keyframes haze{to{background-position:100% 60%}}
</style>"""


@st.cache_data
def data():
    return load_dataset()


def category(value):
    return next(b for b in BANDS if value <= b[0] + 0.05)


def card(col, label, value, color="#E8EAE6"):
    col.markdown(f'<div class="card"><small>{label}</small><b style="color:{color}">{value}</b></div>',
                 unsafe_allow_html=True)


def show(fig, height=380):
    fig.update_layout(template="plotly_dark", height=height, colorway=COLORS,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=10, r=10, t=50, b=10), legend=dict(orientation="h"))
    st.plotly_chart(fig, width="stretch", theme=None)


def gauge(value, title):
    color = category(value)[2]
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, title={"text": title},
        number={"suffix": " µg/m³", "valueformat": ".1f", "font": {"color": color, "size": 46}},
        gauge={"axis": {"range": [0, max(300, value)]}, "bar": {"color": color, "thickness": .35},
               "bgcolor": "#1A1F24", "borderwidth": 0}))
    show(fig, 330)


def download(df, name):
    st.download_button("Download CSV", df.to_csv(index=False), name, "text/csv", key=name)


@st.cache_data
def original_predictions(run_model, config):
    """Original research predictions (mean of three seeds), validation and test."""
    frames = [pd.read_csv(RESULTS / "predictions" / f"{run_model}_{config}_seed{s}.csv",
                          parse_dates=["date"]) for s in SEEDS]
    return pd.concat(frames).groupby(["city", "date", "split"], as_index=False)[
        ["actual", "predicted", "persistence"]].mean()

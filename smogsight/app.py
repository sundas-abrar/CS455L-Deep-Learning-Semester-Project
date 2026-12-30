import streamlit as st
from utils.ui import CSS
from views import home, command, forecast, explorer, lab, about

st.set_page_config("SmogSight", "🌫️", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
pages = [st.Page(m.render, title=t, url_path=u, default=u == "home") for m, t, u in [
    (home, "Home", "home"), (command, "Command Centre", "command"),
    (forecast, "Forecast Studio", "forecast"), (explorer, "City & Season Explorer", "explorer"),
    (lab, "Model Lab", "lab"), (about, "About the Data", "about")]]
st.session_state["forecast_page"] = pages[2]
nav = st.navigation(pages, position="top")
nav.run()
st.caption("PM2.5 values are CAMS Global modelled estimates, not ground-sensor measurements.")

import streamlit as st
from utils.ui import CSS
from views import home, forecast, history, explorer

st.set_page_config("SmogSight", "🌫️", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
pages = [st.Page(m.render, title=t, url_path=u, default=u == "home") for m, t, u in [
    (home, "Home", "home"), (forecast, "Forecast Studio", "forecast"),
    (history, "Historical Analysis", "history"), (explorer, "City & Season Explorer", "explorer")]]
st.session_state["forecast_page"] = pages[1]
nav = st.navigation(pages, position="top")
nav.run()

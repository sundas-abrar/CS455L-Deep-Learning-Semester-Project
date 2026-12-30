import streamlit as st
from utils.ui import card, data


def render():
    st.markdown('<div class="hero"><h1>SmogSight</h1><h3>Seeing Tomorrow\'s Air in Pakistan</h3>'
                '<p>Next-day PM2.5 forecasting for ten cities using deep learning.</p></div>',
                unsafe_allow_html=True)
    if st.button("Explore forecasts →", type="primary"):
        st.switch_page(st.session_state["forecast_page"])
    df = data()
    for col, (label, value) in zip(st.columns(3), [
            ("Cities", df.city.nunique()), ("Daily records", f"{len(df):,}"), ("Architectures", "LSTM · GRU")]):
        card(col, label, value, "#F4A261")
    st.write("Does adding seasonal features improve next-day PM2.5 forecasting? "
             "We compared LSTM and GRU, with and without them, over three seeds.")

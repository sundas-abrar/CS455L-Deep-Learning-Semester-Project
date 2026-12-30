# SmogSight: Seeing Tomorrow's Air in Pakistan

Streamlit app for next-day PM2.5 forecasting in ten Pakistani cities (CS455 project).
PM2.5 values are CAMS Global **modelled estimates**, not ground-sensor measurements.

## Pages
Home, Command Centre, Forecast Studio, City & Season Explorer, Model Lab, About the Data.

## Models
`models/` holds three GRU + seasonal models (seeds 42, 123, 2026), retrained with the original
configuration; they reproduced the original predictions. Other configurations are shown from the
original saved predictions.

## Setup (Windows, Anaconda Prompt, inside `smogsight/`)
    conda create -n smogsight python=3.12 -y
    conda activate smogsight
    pip install -r requirements.txt

Copy `pak_air_quality.csv` to `data/`
([source](https://github.com/junaidaslam2006/pakData), CC BY 4.0, Open-Meteo and Copernicus).

    python verify_local.py     # must print PASS
    python test_phase1.py      # live API check
    streamlit run app.py

## Limitation
Live weather comes from a different source than training data, so live accuracy is unverified.

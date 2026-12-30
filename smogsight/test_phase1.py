"""Lahore checks. Run:  python test_phase1.py"""
import numpy as np
import pandas as pd
from utils.config import *
from utils.preprocessing import load_dataset, load_info, history_window
from utils.predict import predict_pm25
from utils import openmeteo as om

CITY = "Lahore"
lat, lon = load_info()["coordinates"][CITY]
df = load_dataset()
csv = df[(df.city == CITY) & (df.date >= "2025-06-21")].set_index("date")
start, end = csv.index.min().date(), csv.index.max().date()

pm = om.daily_pm25(lat, lon, start, end).reindex(csv.index)
print(f"1) PM2.5 API vs CSV: max difference {np.abs(pm - csv[TARGET]).max():.2f}")

for label, url in [("2) Archive weather (training source)", om.ARCHIVE_URL),
                   ("3) Forecast-model weather", om.OLD_FORECAST_URL)]:
    wx = om.daily_weather(url, lat, lon, start, end).reindex(csv.index)
    print(f"{label} vs CSV, mean absolute difference:")
    print((wx - csv[WEATHER]).abs().mean().round(2).to_string())
    mixed = csv.copy()
    mixed[WEATHER] = wx
    mixed = mixed.rename_axis("date").reset_index()
    mixed["city"] = CITY
    errors, shifts = [], []
    for day in pd.date_range("2025-06-28", end):
        new = predict_pm25(history_window(mixed, CITY, day), CITY)
        old = predict_pm25(history_window(df, CITY, day), CITY)
        errors.append(abs(new - csv.loc[day, TARGET]))
        shifts.append(abs(new - old))
    print(f"   GRU test MAE {np.mean(errors):.2f} | mean change from CSV inputs {np.mean(shifts):.2f}")

days = om.recent_days(lat, lon)
print("4) Last 7 completed days:")
print(days.to_string(index=False))
target = days.date.max() + pd.Timedelta(days=1)
print(f"GRU seasonal forecast for {target.date()}: {predict_pm25(days, CITY):.1f} µg/m³")
print("CAMS modelled estimate, not a ground-sensor measurement. Not yet verified.")

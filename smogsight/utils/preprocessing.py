import json
import numpy as np
import pandas as pd
from .config import *


def load_dataset():
    return pd.read_csv(DATA_PATH, parse_dates=["date"])


def load_info():
    """Reads the preprocessing_config.json saved with the retrained models."""
    cfg = json.loads((MODEL_DIR / "preprocessing_config.json").read_text())
    if cfg["feature_order"] != SEASONAL_FEATURES or cfg["window"] != WINDOW:
        raise ValueError("Saved feature order or window does not match the app.")
    cols = [TARGET] + cfg["other_scaled_columns"]
    target, other = cfg["target_scaler"], cfg["other_scaler"]
    return {"mean": dict(zip(cols, target["mean"] + other["mean"])),
            "scale": dict(zip(cols, target["scale"] + other["scale"])),
            "coordinates": {c: [v["latitude_deg"], v["longitude_deg"]]
                            for c, v in cfg["coordinates"].items()}}


def make_window(days, city, info, seasonal=True):
    """days: exactly 7 consecutive rows (date, PM2.5, weather). Returns shape (1, 7, n)."""
    d = days.sort_values("date").reset_index(drop=True).copy()
    if city not in CITIES:
        raise ValueError(f"Unknown city: {city}")
    if len(d) != WINDOW or (d["date"].diff().dropna() != pd.Timedelta(days=1)).any():
        raise ValueError("Need exactly 7 consecutive days.")
    missing = [c for c in [TARGET] + WEATHER if d[c].isna().any()]
    if missing:
        raise ValueError(f"Missing values in: {', '.join(missing)}")
    d["month"] = d["date"].dt.month.astype(float)
    d["month_sin"] = np.sin(2 * np.pi * d["month"] / 12)
    d["month_cos"] = np.cos(2 * np.pi * d["month"] / 12)
    for c in CITIES:
        d[f"city_{c}"] = float(c == city)
    for c in SCALED:                               # scaler fitted on training data only
        d[c] = (d[c] - info["mean"][c]) / info["scale"][c]
    features = SEASONAL_FEATURES if seasonal else BASE_FEATURES
    return d[features].to_numpy(dtype="float32")[None]


def history_window(df, city, target_date):
    """The 7 days before target_date from the dataset."""
    start = pd.Timestamp(target_date) - pd.Timedelta(days=WINDOW)
    mask = (df.city == city) & (df.date >= start) & (df.date < pd.Timestamp(target_date))
    return df.loc[mask, ["date", TARGET] + WEATHER]

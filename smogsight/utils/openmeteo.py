"""Open-Meteo access, using the same requests and daily rules as the pakData build script."""
from datetime import datetime, timedelta, timezone
import pandas as pd
import requests
from .config import TARGET, WEATHER

AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
OLD_FORECAST_URL = "https://historical-forecast-api.open-meteo.com/v1/forecast"
TZ = "Asia/Karachi"
MIN_HOURS = 20          # same rule as the dataset
WX = dict(zip(["temperature_2m_max", "temperature_2m_min", "precipitation_sum",
               "wind_speed_10m_max", "relative_humidity_2m_mean"], WEATHER))


class DataError(Exception):
    pass


def get_json(url, params):
    try:
        r = requests.get(url, params=params, timeout=60)
        body = r.json()
    except (requests.RequestException, ValueError) as e:
        raise DataError(f"Could not reach Open-Meteo: {e}")
    if r.status_code != 200 or body.get("error"):
        raise DataError(f"Open-Meteo error: {body.get('reason', r.status_code)}")
    return body


def daily_pm25(lat, lon, start, end):
    body = get_json(AIR_URL, {"latitude": lat, "longitude": lon, "hourly": "pm2_5",
                              "domains": "cams_global", "timezone": TZ,
                              "start_date": str(start), "end_date": str(end)})
    h = pd.DataFrame(body["hourly"])
    g = h.groupby(pd.to_datetime(h["time"]).dt.normalize())["pm2_5"]
    return g.mean().where(g.count() >= MIN_HOURS).round(2).rename(TARGET)


def daily_weather(url, lat, lon, start, end):
    body = get_json(url, {"latitude": lat, "longitude": lon, "daily": ",".join(WX),
                          "timezone": TZ, "start_date": str(start), "end_date": str(end)})
    d = pd.DataFrame(body["daily"])
    d.index = pd.to_datetime(d.pop("time"))
    return d.rename(columns=WX)[WEATHER].astype(float)


def pkt_today():
    return datetime.now(timezone(timedelta(hours=5))).date()


def recent_days(lat, lon):
    """Last 7 COMPLETED days. Raises DataError instead of filling gaps."""
    end = pkt_today() - timedelta(days=1)
    start = end - timedelta(days=6)
    d = daily_weather(FORECAST_URL, lat, lon, start, end).join(daily_pm25(lat, lon, start, end))
    d = d.reindex(pd.date_range(start, end))
    bad = d[d.isna().any(axis=1)]
    if len(bad):
        raise DataError("Incomplete data for: " + ", ".join(str(x.date()) for x in bad.index))
    return d.rename_axis("date").reset_index()


def window_until(lat, lon, end):
    """7 days ending on `end`. end=today includes forecast hours (provisional)."""
    start = end - timedelta(days=6)
    d = daily_weather(FORECAST_URL, lat, lon, start, end).join(daily_pm25(lat, lon, start, end))
    d = d.reindex(pd.date_range(start, end))
    bad = d[d.isna().any(axis=1)]
    if len(bad):
        raise DataError("Incomplete data for: " + ", ".join(str(x.date()) for x in bad.index))
    return d.rename_axis("date").reset_index()

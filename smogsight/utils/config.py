from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "pak_air_quality.csv"
MODEL_DIR = ROOT / "models"
TARGET = "pm2_5_ugm3"
WEATHER = ["temp_max_c", "temp_min_c", "precip_mm", "wind_speed_max_kmh", "rel_humidity_mean_pct"]
SEASONAL = ["month", "month_sin", "month_cos"]
CITIES = sorted(["Lahore", "Karachi", "Islamabad", "Peshawar", "Faisalabad",
                 "Multan", "Quetta", "Gujranwala", "Rawalpindi", "Hyderabad"])
CITY_COLS = [f"city_{c}" for c in CITIES]          # alphabetical, as in the notebook
BASE_FEATURES = [TARGET] + WEATHER + CITY_COLS     # 16
SEASONAL_FEATURES = BASE_FEATURES + SEASONAL       # 19
SCALED = [TARGET] + WEATHER + ["month"]
SEEDS = [42, 123, 2026]
WINDOW = 7
TRAIN_END, VAL_END = "2024-12-22", "2025-06-27"

"""Checks that the models on this computer give the original predictions."""
import numpy as np
import pandas as pd
import tensorflow as tf
from utils.config import *
from utils.preprocessing import load_dataset, load_info, history_window, make_window

URL = ("https://raw.githubusercontent.com/sundas-abrar/CS455L-Deep-Learning-Semester-Project"
       "/main/results/predictions/GRU_with_season_seed{}.csv")

df, info = load_dataset().dropna(subset=[TARGET]), load_info()
windows, all_ok = None, True
for seed in SEEDS:
    ref = pd.read_csv(URL.format(seed), parse_dates=["date"])
    if windows is None:
        windows = np.concatenate([make_window(history_window(df, r.city, r.date), r.city, info)
                                  for r in ref.itertuples()])
    model = tf.keras.models.load_model(MODEL_DIR / f"GRU_with_season_seed{seed}.keras",
                                       compile=False)
    pred = model.predict(windows, batch_size=256, verbose=0).ravel()
    pred = pred * info["scale"][TARGET] + info["mean"][TARGET]
    diff = np.abs(pred - ref.predicted.to_numpy()).max()
    all_ok &= bool(diff < 0.01)
    print(f"seed {seed}: max difference {diff:.6f}")
print("PASS" if all_ok else "FAIL")

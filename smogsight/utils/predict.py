from functools import lru_cache
import numpy as np
import tensorflow as tf
from .config import *
from .preprocessing import load_info, make_window


@lru_cache(maxsize=None)
def load_models(name="GRU", seasonal=True):
    if name != "GRU" or not seasonal:
        raise ValueError("Only GRU with seasonal features has a saved model.")
    config = "with_season"
    return [tf.keras.models.load_model(MODEL_DIR / f"{name}_{config}_seed{s}.keras",
                                       compile=False) for s in SEEDS]


def predict_pm25(days, city, name="GRU", seasonal=True):
    """Mean of the three seeds, in µg/m³."""
    info = load_info()
    x = make_window(days, city, info, seasonal)
    scaled = np.mean([m(x, training=False).numpy()[0, 0] for m in load_models(name, seasonal)])
    return float(scaled * info["scale"][TARGET] + info["mean"][TARGET])

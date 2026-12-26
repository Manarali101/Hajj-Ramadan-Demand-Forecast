"""Change every value after the forecast date. Forecasts must not move."""
import os, sys
from pathlib import Path
import numpy as np
import pandas as pd
os.chdir(Path(__file__).resolve().parents[1]); sys.path.insert(0, "scripts")
from models import MODELS
d = pd.read_csv("data/weekly.csv", parse_dates=["week"]); cal = pd.read_csv("data/calendar.csv", parse_dates=["week"])
y = d.pivot(index="week", columns="city", values="value").interpolate(); y.index = pd.DatetimeIndex(y.index)
o = pd.Timestamp("2025-01-05"); z = y.copy(); z.loc[z.index > o] *= np.random.default_rng(0).uniform(.1, 9, z.loc[z.index > o].shape)
for n, f in MODELS.items():
    r = [f(v.loc[:o][["Makkah"]], cal, o, 8, **({"train_cities": v.loc[:o]} if n == "XGBoost" else {}))["Makkah"] for v in (y, z)]
    assert np.allclose(*r), n
    print("ok:", n)

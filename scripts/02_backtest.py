"""Rolling-origin test: stand at a past week, forecast the next 8, compare, move on 2 weeks."""
import os, sys
from pathlib import Path
import numpy as np
import pandas as pd

os.chdir(Path(__file__).resolve().parents[1]); sys.path.insert(0, "scripts")
from models import MODELS, W

HORIZON, STEP, FIRST = 8, 2, pd.Timestamp("2022-12-04")
CITIES = ["Makkah", "Madinah", "Jeddah"]
d = pd.read_csv("data/weekly.csv", parse_dates=["week"]); cal = pd.read_csv("data/calendar.csv", parse_dates=["week"])
y = d.pivot(index="week", columns="city", values="value").interpolate()  # one missing week, June 2020
y.index = pd.DatetimeIndex(y.index)
origins = [k for k in y.index if k >= FIRST and k < y.index[-1]][::STEP]
rows = []
for i, o in enumerate(origins):
    known = y.loc[:o]
    for name, f in MODELS.items():
        kw = {"train_cities": known} if name == "XGBoost" else {}
        r = f(known[CITIES], cal, o, HORIZON, **kw)
        for c in CITIES:
            for h in range(1, HORIZON + 1):
                k = o + W * h
                if k in y.index:
                    rows.append((name, c, o, h, k, r[c][h - 1], y.at[k, c]))
    print(i + 1, "/", len(origins), o.date(), flush=True)
r = pd.DataFrame(rows, columns=["model", "city", "origin", "horizon", "week", "forecast", "actual"]).merge(cal[["week", "season", "hijri_year"]])
r.to_csv("results/backtest.csv", index=False)

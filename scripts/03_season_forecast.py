"""Forecast Ramadan 1448 from today's position, and measure that exact task on the last four Ramadans.

Today the data ends 9 weeks before Ramadan 1448 begins, so each past test also stops 9 weeks before.
"""
import os, sys
from pathlib import Path
import numpy as np
import pandas as pd

os.chdir(Path(__file__).resolve().parents[1]); sys.path.insert(0, "scripts")
from models import MODELS, W

CITIES = ["Makkah", "Madinah", "Jeddah"]
d = pd.read_csv("data/weekly.csv", parse_dates=["week"]); cal = pd.read_csv("data/calendar.csv", parse_dates=["week"])
y = d.pivot(index="week", columns="city", values="value").interpolate(); y.index = pd.DatetimeIndex(y.index)
season = cal[cal.season.isin(["Ramadan", "Eid al-Fitr"]) & (cal.season != "Normal")]
first = cal[cal.season == "Ramadan"].groupby("hijri_year").week.min()
lead = int((first[1448] - y.index[-1]) / W)
print("weeks from last data to first Ramadan week:", lead, first[1448].date())


def run(year, origin):
    known = y.loc[:origin]
    wk = season[(season.week > origin) & (season.week <= first[year] + 5 * W)].week
    H = int((wk.max() - origin) / W); out = []
    for name, f in MODELS.items():
        r = f(known[CITIES], cal, origin, H, **({"train_cities": known} if name == "XGBoost" else {}))
        for c in CITIES:
            for k in wk:
                out.append((year, name, c, k, r[c][int((k - origin) / W) - 1]))
    return pd.DataFrame(out, columns=["hijri_year", "model", "city", "week", "forecast"]).merge(cal[["week", "season", "hijri_day"]])


t = pd.concat([run(k, first[k] - W * lead) for k in (1444, 1445, 1446, 1447)])
t["actual"] = [y.at[k, c] for k, c in zip(t.week, t.city)]
t.to_csv("results/season_test.csv", index=False)
f = run(1448, y.index[-1]); f.to_csv("results/forecast_1448.csv", index=False)

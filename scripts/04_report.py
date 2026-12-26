"""Score the forecasts and write the result tables."""
import os
from pathlib import Path
import numpy as np
import pandas as pd

os.chdir(Path(__file__).resolve().parents[1])
AVG = "Average of both"
def add_average(t):
    k = [c for c in t if c not in ("model", "forecast")]
    p = t.pivot(index=k, columns="model", values="forecast").reset_index()
    p[AVG] = (p.Prophet + p.XGBoost) / 2
    return p.melt(k, var_name="model", value_name="forecast")
def wape(g): return 100 * (g.forecast - g.actual).abs().sum() / g.actual.sum()
def score(t, by): return pd.Series({k: wape(g) for k, g in t.groupby(["model"] + by)}).unstack() if by else pd.Series({k: wape(g) for k, g in t.groupby("model")})

r = add_average(pd.read_csv("results/backtest.csv", parse_dates=["week", "origin"]))
s = add_average(pd.read_csv("results/season_test.csv", parse_dates=["week"]))
f = add_average(pd.read_csv("results/forecast_1448.csv", parse_dates=["week"]))
ORDER = ["Recent average", "Last year (Hijri)", "Prophet", "XGBoost", AVG]
a = score(r, ["season"]).assign(All=score(r, []))[["Normal", "Ramadan", "Eid al-Fitr", "Hajj", "All"]].loc[ORDER].round(1)
b = score(s, ["hijri_year"]).assign(All=score(s, [])).loc[ORDER].round(1)
a.to_csv("results/wape_by_season.csv"); b.to_csv("results/wape_nine_weeks_ahead.csv"); print(a, "\n", b)
tot = s[s.model == AVG].groupby(["city", "hijri_year"])[["forecast", "actual"]].sum(); tot["error_pct"] = (100 * (tot.forecast / tot.actual - 1)).round(1)
tot.round(0).assign(error_pct=tot.error_pct).to_csv("results/season_totals.csv"); print(tot.error_pct.unstack())
g = f[f.model == AVG].copy()
m = s[s.model == AVG].assign(q=lambda d: d.actual / d.forecast)
q = m.groupby("city").q.quantile([.1, .9]).unstack()
g["low"] = g.forecast * g.city.map(q[.1]); g["high"] = g.forecast * g.city.map(q[.9])
g[["low", "high", "forecast"]] = g[["low", "high", "forecast"]].round(0)
g[["city", "week", "season", "forecast", "low", "high"]].sort_values(["city", "week"]).to_csv("results/forecast_1448_summary.csv", index=False)
print(g.groupby("city").forecast.sum())

# how much each season lifts spending over normal weeks within 10 weeks of it
d = pd.read_csv("data/weekly.csv", parse_dates=["week"]); d = d[d.week >= "2022-07-31"]
up = []
for c, x in d[d.city.isin(["Makkah", "Madinah", "Jeddah"])].groupby("city"):
    n = x[x.season == "Normal"]
    for z in x[x.season != "Normal"].itertuples():
        lab = {"Ramadan": "Ramadan, last 10 days" if z.ram_late >= .5 else "Ramadan, first 20 days"}.get(z.season, z.season)
        up.append((c, lab, z.value / n[(n.week - z.week).abs() <= pd.Timedelta(days=70)].value.median() - 1))
up = pd.DataFrame(up, columns=["city", "season", "uplift"]).groupby(["season", "city"]).uplift.median().unstack().mul(100).round(0)
up.to_csv("results/season_uplift.csv"); print(up)

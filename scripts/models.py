"""Four forecasters with one interface: f(history, calendar, origin, horizon) -> forecasts.

history: weekly values up to and including the origin week (city x week). Nothing after it is visible.
"""
import logging
from datetime import timedelta
from functools import lru_cache
import numpy as np
import pandas as pd
from hijridate import Gregorian, Hijri
from prophet import Prophet
from xgboost import XGBRegressor

for n in ("prophet", "cmdstanpy"):
    logging.getLogger(n).setLevel(logging.ERROR)

EVENTS = ["ram_early", "ram_late", "eid_fitr", "after_fitr", "pre_hajj", "hajj", "after_hajj", "pre_ramadan", "payday", "national", "founding"]
W = pd.Timedelta(days=7)
LEVEL_WEEKS = 8


@lru_cache(None)
def same_hijri_day_last_year(d):
    h = Gregorian(d.year, d.month, d.day).to_hijri()
    day = min(h.day, Hijri(h.year - 1, h.month, 1).month_length())
    g = Hijri(h.year - 1, h.month, day).to_gregorian()
    return pd.Timestamp(g.year, g.month, g.day)


@lru_cache(None)
def last_year_weights(week):
    """Which weeks last year held the same seven Hijri days."""
    out = {}
    for i in range(7):
        g = same_hijri_day_last_year((week + timedelta(i)).date())
        start = g - pd.Timedelta(days=(g.dayofweek + 1) % 7)  # weeks start on Sunday
        out[start] = out.get(start, 0) + 1 / 7
    return tuple(out.items())


def last_year(y, week):
    v = [(y.get(k, np.nan), w) for k, w in last_year_weights(week)]
    return sum(a * w for a, w in v)


def targets(origin, horizon):
    return [origin + W * h for h in range(1, horizon + 1)]


def recent_average(hist, cal, origin, horizon):
    return {c: np.repeat(hist[c].iloc[-4:].mean(), horizon) for c in hist}


def hijri_last_year(hist, cal, origin, horizon):
    out = {}
    for c in hist:
        y = hist[c].to_dict()
        recent = hist.index[-LEVEL_WEEKS:]
        growth = hist[c].iloc[-LEVEL_WEEKS:].mean() / np.mean([last_year(y, k) for k in recent])
        out[c] = np.array([last_year(y, k) * growth for k in targets(origin, horizon)])
    return out


def prophet(hist, cal, origin, horizon):
    out = {}
    for c in hist:
        d = pd.DataFrame({"ds": hist.index, "y": np.log(hist[c].values)}).merge(cal[["week"] + EVENTS], left_on="ds", right_on="week")
        m = Prophet(weekly_seasonality=False, daily_seasonality=False, yearly_seasonality=3, changepoint_prior_scale=0.05)
        for e in EVENTS:
            m.add_regressor(e, standardize=False, prior_scale=1.0)
        m.fit(d)
        f = pd.DataFrame({"ds": targets(origin, horizon)}).merge(cal[["week"] + EVENTS], left_on="ds", right_on="week")
        out[c] = np.exp(m.predict(f).yhat.values)
    return out


def _rows(y, flags, origins, horizon, last_known):
    X, t = [], []
    for o in origins:
        recent = [o - W * i for i in range(LEVEL_WEEKS)]
        lv = [y.get(k, np.nan) for k in recent]
        if np.isnan(lv).any():
            continue
        level = np.median(lv)
        ly_level = np.median([last_year(y, k) for k in recent])
        rf = np.mean([flags[k] for k in recent], axis=0)
        for h, k in enumerate(targets(o, horizon), 1):
            if last_known is not None and k > last_known:
                continue
            doy = 2 * np.pi * k.dayofyear / 365.25
            X.append([h, *flags[k], *rf, np.log(last_year(y, k) / ly_level), np.sin(doy), np.cos(doy), np.log(y[o] / level), level])
            t.append(np.log(y[k] / level) if last_known is not None else np.nan)
    return np.array(X), np.array(t)


def xgboost(hist, cal, origin, horizon, train_cities=None):
    """One model for all cities. Target: log change against the median of the last 8 weeks."""
    flags = {k: v for k, v in zip(cal.week, cal[EVENTS].values)}
    pool = train_cities if train_cities is not None else hist
    Xs, ts = [], []
    for c in pool:
        y = pool[c].to_dict()
        X, t = _rows(y, flags, pool.index[LEVEL_WEEKS - 1:-1], horizon, origin)
        Xs.append(X); ts.append(t)
    X, t = np.vstack(Xs)[:, :-1], np.concatenate(ts)  # the level itself is not a feature
    m = XGBRegressor(n_estimators=400, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, min_child_weight=5, random_state=0, n_jobs=2)
    m.fit(X, t)
    out = {}
    for c in hist:
        P, _ = _rows(hist[c].to_dict(), flags, [origin], horizon, None)
        out[c] = np.exp(m.predict(P[:, :-1])) * P[:, -1]
    return out


MODELS = {"Recent average": recent_average, "Last year (Hijri)": hijri_last_year, "Prophet": prophet, "XGBoost": xgboost}

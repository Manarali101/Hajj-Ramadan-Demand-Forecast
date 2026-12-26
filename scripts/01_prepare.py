"""Join three public copies of SAMA's weekly POS series and add the Hijri calendar.

Output: data/weekly.csv, one row per city and week, value in million SAR.
"""
import os
from datetime import date, timedelta
from pathlib import Path
import pandas as pd
from hijridate import Gregorian

os.chdir(Path(__file__).resolve().parents[1])
CITIES = {  # name here: spellings in the sources
    "Makkah": ["MAKKAH", "Makkah"], "Madinah": ["MADINA", "Al-Madinah"], "Jeddah": ["JEDDAH", "Jeddah"],
    "Riyadh": ["RIYADH", "Riyadh"], "Dammam": ["DAMMAM", "Dammam"], "Khobar": ["KHOBAR", "Al-Khubar"],
    "Tabuk": ["TABOUK", "Tabouk"], "Hail": ["HAIL", "Hayel"], "Abha": ["ABHA", "Abha"], "Buraidah": ["BURAIDAH", "Buraidah"],
}
NAME = {s: c for c, xs in CITIES.items() for s in xs}


def kapsarc(path):
    d = pd.read_csv(path, encoding="utf-8-sig")
    d = d[(d.number_value_change_transactions == "Value of Transactions (In Thousand SAR)") & (d.sectors == "Total")]
    d = d.assign(city=d.city.map(NAME)).dropna(subset=["city"])
    assert not d.duplicated(["starting_date", "city"]).any()
    return d.set_index(["city", "starting_date"]).value / 1000


a = kapsarc("data/raw/kapsarc_2020_2025.csv")
b = kapsarc("data/raw/kapsarc_detailed_2025_2026.csv")
p = pd.read_csv("data/raw/sama_reports_2025_2026.csv")
p = p[p.dimension == "city"].assign(city=lambda d: d.name.map(NAME)).dropna(subset=["city"])
c = p.set_index(["city", "week_start"]).value_sar_k / 1000
c.index.names = ["city", "starting_date"]
j = pd.concat([a, b, c], axis=1, keys=["a", "b", "c"]).sort_index()
for x, y in (("a", "b"), ("b", "c")):
    o = j.dropna(subset=[x, y])
    diff = (o[x] / o[y] - 1).abs()
    print(f"overlap {x}/{y}: {len(o)} rows, {(diff > .001).sum()} differ by more than 0.1%, max {diff.max():.2%}")
    print(o[diff > .001].round(1).head(12).to_string())
# newest report wins, because SAMA revises recent weeks
w = j.c.fillna(j.b).fillna(j.a).rename("value").reset_index().rename(columns={"starting_date": "week"})
w["week"] = pd.to_datetime(w.week)


def day_flags(d):
    h = Gregorian(d.year, d.month, d.day).to_hijri()
    m, n = h.month, h.day
    return dict(ram_early=m == 9 and n <= 20, ram_late=m == 9 and n > 20, eid_fitr=m == 10 and n <= 4, after_fitr=m == 10 and 5 <= n <= 11,
                pre_hajj=m == 12 and n <= 7, hajj=m == 12 and 8 <= n <= 13, after_hajj=m == 12 and 14 <= n <= 20,
                pre_ramadan=m == 8 and n >= 23, payday=d.day == 27, national=(d.month, d.day) == (9, 23), founding=(d.month, d.day) == (2, 22))


weeks = pd.date_range(w.week.min(), "2027-06-27", freq="7D")
rows = []
for s in weeks:
    f = pd.DataFrame([day_flags((s + timedelta(i)).date()) for i in range(7)])
    r = f.mean().to_dict()
    for k in ("payday", "national", "founding"):
        r[k] = float(f[k].any())
    mid = (s + timedelta(3)).date(); h = Gregorian(mid.year, mid.month, mid.day).to_hijri()
    rows.append(dict(week=s, hijri_year=h.year, hijri_month=h.month, hijri_day=h.day, **r))
cal = pd.DataFrame(rows)
cal["season"] = "Normal"
cal.loc[cal.ram_early + cal.ram_late >= .5, "season"] = "Ramadan"
cal.loc[(cal.season == "Normal") & (cal.eid_fitr >= .4), "season"] = "Eid al-Fitr"
cal.loc[(cal.season == "Normal") & (cal.pre_hajj + cal.hajj >= .5), "season"] = "Hajj"
cal.to_csv("data/calendar.csv", index=False)
full = pd.MultiIndex.from_product([CITIES, weeks[weeks <= w.week.max()]], names=["city", "week"]).to_frame(index=False)
out = full.merge(w, how="left").merge(cal)
print("missing weeks:\n", out[out.value.isna()].groupby("city").week.agg(["count", "min", "max"]).to_string())
out.to_csv("data/weekly.csv", index=False)
print(out.week.min(), out.week.max(), out.groupby("city").value.count().to_dict())

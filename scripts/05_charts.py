"""Draw the README charts. Gold always means Ramadan or our final forecast."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

os.chdir(Path(__file__).resolve().parents[1]); Path("images").mkdir(exist_ok=True)
NIGHT, TEXT, MUTED, LINE, GOLD, SKY, SLATE = "#0D1828", "#F4EFE4", "#9AA8BC", "#22324A", "#E5B24D", "#74B3E0", "#53647C"
for f in Path("fonts").glob("*.ttf"):
    font_manager.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": ["Report Sans", "DejaVu Sans"], "font.size": 13, "text.color": TEXT,
    "figure.facecolor": NIGHT, "axes.facecolor": NIGHT, "savefig.facecolor": NIGHT, "axes.edgecolor": LINE, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "grid.color": LINE, "grid.linewidth": .9, "axes.axisbelow": True, "xtick.bottom": False, "ytick.left": False, "figure.dpi": 130})
X0 = .045


def page(h, title, sub):
    fig = plt.figure(figsize=(12.8, h))
    fig.text(X0, 1 - .42 / h, title, fontsize=25, fontweight="semibold", va="top")
    fig.text(X0, 1 - .95 / h, sub, fontsize=14.5, color=MUTED, va="top")
    return fig


def key(fig, y, items):
    """Legend, right-aligned on the subtitle line."""
    x = .955
    for t, c in reversed(items):
        h = fig.text(x, y, t, ha="right", va="top", fontsize=14.5, color=TEXT)
        fig.canvas.draw(); b = h.get_window_extent().transformed(fig.transFigure.inverted())
        fig.add_artist(plt.Line2D([b.x0 - .026, b.x0 - .008], [(b.y0 + b.y1) / 2] * 2, color=c, lw=4, solid_capstyle="round")); x = b.x0 - .045


def save(fig, name):
    fig.savefig(f"images/{name}.png"); plt.close(fig)


d = pd.read_csv("data/weekly.csv", parse_dates=["week"]); k = d[d.city == "Makkah"].reset_index(drop=True)

# 1 history
fig = page(6.4, "Ramadan lights up Makkah's spending", "Weekly card spending in Makkah, SAR million")
ax = fig.add_axes([X0 + .03, .09, .915, .66]); ax.grid(axis="y")
ax.plot(k.week, k.value, color=SLATE, lw=1.6)
for se, col, a in (("Ramadan", GOLD, .22), ("Hajj", SKY, .18)):
    for y, x in k[k.season == se].groupby("hijri_year"):
        seg = k.loc[max(x.index.min() - 1, 0):min(x.index.max() + 1, len(k) - 1)]
        ax.fill_between(seg.week, seg.value, color=col, alpha=a, lw=0); ax.plot(seg.week, seg.value, color=col, lw=2.8, solid_capstyle="round")
        if se == "Ramadan" and y > 1441:
            t = x.loc[x.value.idxmax()]; ax.scatter(t.week, t.value, s=46, color=GOLD, zorder=5)
            ax.annotate(f"{t.value:,.0f}", (t.week, t.value), xytext=(0, 10), textcoords="offset points", ha="center", fontsize=14, fontweight="semibold", color=GOLD)
ax.set_ylim(0, 1380); ax.set_yticks([0, 400, 800, 1200], ["0", "400", "800", "1,200"]); ax.margins(x=.01)
key(fig, 1 - .95 / 6.4, (("Ramadan", GOLD), ("Hajj", SKY), ("Other weeks", SLATE)))
save(fig, "makkah_history")

# 2 models
a = pd.read_csv("results/wape_by_season.csv", index_col=0); order = ["Average of both", "XGBoost", "Prophet", "Last year (Hijri)", "Recent average"]
fig = page(5.6, "Two models together beat either one alone", "Average forecast error, 1 to 8 weeks ahead. Lower is better.")
for i, (se, t) in enumerate((("All", "All weeks"), ("Ramadan", "Ramadan"), ("Hajj", "Hajj"))):
    ax = fig.add_axes([.215 + i * .262, .08, .225, .56]); v = a.loc[order, se]
    ax.barh(range(5), v, .56, color=[GOLD] + [SLATE] * 4); ax.set_xlim(0, 20.5); ax.invert_yaxis(); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
    ax.set_yticks(range(5), ["Prophet + XGBoost", "XGBoost", "Prophet", "Last year, same\nHijri week", "Recent average"] if i == 0 else [""] * 5)
    if i == 0:
        for j, l in enumerate(ax.get_yticklabels()): l.set_color(GOLD if j == 0 else TEXT); l.set_fontweight("semibold" if j == 0 else "normal")
    for j, x in enumerate(v): ax.text(x + .45, j, f"{x:.1f}%", va="center", fontsize=14, color=GOLD if j == 0 else TEXT, fontweight="semibold" if j == 0 else "normal")
    ax.text(0, -.85, t, fontsize=15, fontweight="semibold")
save(fig, "model_comparison")

# 3 past Ramadans
s = pd.read_csv("results/season_test.csv", parse_dates=["week"]); s = s[(s.city == "Makkah") & s.model.isin(["Prophet", "XGBoost"])].groupby(["hijri_year", "week"])[["forecast", "actual"]].mean().reset_index()
fig = page(5.6, "Nine weeks early, it found the peak in three of four years", "Makkah, week by week from the start of Ramadan, SAR million")
for i, (y, x) in enumerate(s.groupby("hijri_year")):
    ax = fig.add_axes([X0 + .03 + i * .235, .13, .2, .5]); n = np.arange(1, len(x) + 1)
    ax.fill_between(n, x.actual, color=SLATE, alpha=.35, lw=0); ax.plot(n, x.actual, color=TEXT, lw=2.4); ax.plot(n, x.forecast, color=GOLD, lw=2.8, marker="o", ms=6)
    ax.set_ylim(0, 1350); ax.set_xlim(.8, 5.2); ax.set_xticks(n, [str(q) for q in n]); ax.set_yticks([0, 400, 800, 1200], ["0", "400", "800", "1,200"] if i == 0 else [""] * 4); ax.grid(axis="y")
    ax.text(.8, 1420, f"{y} AH", fontsize=15, fontweight="semibold")
key(fig, 1 - .95 / 5.6, (("Actual", TEXT), ("Forecast", GOLD)))
save(fig, "ramadan_tests")

# 4 forecast
g = pd.read_csv("results/forecast_1448_summary.csv", parse_dates=["week"]); x = g[g.city == "Makkah"].sort_values("week"); n = np.arange(len(x))
fig = page(6, "Ramadan 2027: Makkah could reach SAR 1.13 billion in one week", "Forecast weekly card spending, SAR million")
ax = fig.add_axes([X0 + .03, .12, .915, .62]); ax.grid(axis="y")
norm = k[(k.week >= "2026-10-11") & (k.week <= "2026-12-06")].value.mean()
ax.bar(n, x.forecast, .52, color=[GOLD if v == x.forecast.max() else "#8D7440" for v in x.forecast])
ax.vlines(n, x.low, x.high, color=TEXT, lw=1.6)
for i, (v, h) in enumerate(zip(x.forecast, x.high)): ax.text(i, h + 28, f"{v:,.0f}", ha="center", fontsize=19 if v == x.forecast.max() else 15, fontweight="semibold", color=GOLD if v == x.forecast.max() else TEXT)
ax.plot([-.6, 4.36], [norm, norm], color=SKY, lw=1.6, ls=(0, (4, 4))); ax.text(4.42, norm, f"Average of the\nlast 9 weeks\n{norm:,.0f}", color=SKY, ha="left", va="center", fontsize=13)
ax.set_xlim(-.6, 5.15); ax.set_ylim(0, 1480); ax.set_yticks([0, 400, 800, 1200], ["0", "400", "800", "1,200"])
ax.set_xticks(n, [f"{w:%-d %b}\n{t}" for w, t in zip(x.week, ("Ramadan begins", "Week 2", "Week 3", "Last ten days", "Eid al-Fitr"))])
fig.text(.955, 1 - .95 / 6, "White lines: 80% of past errors fell in this range", ha="right", va="top", fontsize=14.5, color=MUTED)
save(fig, "forecast_1448")

# 5 season uplift
u = pd.read_csv("results/season_uplift.csv", index_col=0).loc[["Ramadan, first 20 days", "Ramadan, last 10 days", "Eid al-Fitr", "Hajj"]]
fig = page(5.2, "Each city has its own season", "Spending against normal weeks, median since August 2022")
for i, c in enumerate(("Makkah", "Madinah", "Jeddah")):
    ax = fig.add_axes([.215 + i * .262, .07, .225, .56]); v = u[c]
    ax.barh(range(4), v, .54, color=[GOLD, GOLD, SLATE, SKY]); ax.axvline(0, color=MUTED, lw=1); ax.set_xlim(-32, 98); ax.invert_yaxis(); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
    ax.set_yticks(range(4), ["Ramadan, first 20 days", "Ramadan, last 10 days", "Eid al-Fitr", "Hajj"] if i == 0 else [""] * 4)
    if i == 0: ax.tick_params(axis="y", colors=TEXT)
    for j, q in enumerate(v): ax.text(q + (3 if q >= 0 else -3), j, f"{q:+.0f}%", va="center", ha="left" if q >= 0 else "right", fontsize=14, fontweight="semibold")
    ax.text(0, -.85, c, fontsize=15, fontweight="semibold")
save(fig, "season_uplift")

# Ramadan and Hajj Demand Forecast

Weekly forecasts of card spending in Makkah, Madinah and Jeddah, comparing two simple baselines with Prophet and XGBoost on official Saudi Central Bank (SAMA) data, May 2020 to December 2026.

**By Manar Ali Alsubhi** · Python, Prophet, XGBoost, pandas

![Makkah weekly spending](images/makkah_history.png)

## Main results

1. **Averaging Prophet and XGBoost is the most accurate choice.** Its error is 6.4% of actual spending, against 11.6% for the better baseline.
2. **Neither model wins everywhere.** Prophet is better in Ramadan (6.1% against 8.6%). XGBoost is better in Hajj and in normal weeks.
3. **It works early enough to plan.** Nine weeks before Ramadan, the average was off by 5.7%. It found Makkah's peak week in three of the last four years.
4. **Ramadan matters far more than Hajj for spending in Makkah.** The last ten days of Ramadan run 77% above normal weeks, and Hajj runs 10% above.

## Forecast for Ramadan 1448 (2027)

![Forecast for Ramadan 1448](images/forecast_1448.png)

Makkah is expected to spend about SAR 4.1 billion in the five weeks from 7 February 2027, with a peak of SAR 1.13 billion in the week of 28 February. In the past four years, this total was off by 0.3% to 7.2%, and the larger misses were too low.

## Why the calendar is the hard part

Ramadan moves about 11 days earlier each year, so a model that learns "March is busy" is soon wrong. Each week here carries its share of Hijri days: early Ramadan, the last ten days, Eid, the days before Hajj, and Hajj itself. The 27th, the usual government payday, is also marked.

![Season uplift by city](images/season_uplift.png)

## How the models were compared

I stood at 105 past dates, forecast the next eight weeks from each, and compared the result with what happened. Error is WAPE: total absolute error as a share of actual spending.

![Model comparison](images/model_comparison.png)

| Model | Normal | Ramadan | Eid al-Fitr | Hajj | All |
|---|---|---|---|---|---|
| Recent average (last 4 weeks) | 10.8% | 16.7% | 21.3% | 14.2% | 11.6% |
| Last year, same Hijri week | 11.6% | 12.2% | 11.0% | 9.4% | 11.6% |
| Prophet | 8.1% | 6.1% | 15.1% | 9.8% | 8.0% |
| XGBoost | 6.6% | 8.6% | 12.3% | 7.7% | 6.9% |
| **Average of Prophet and XGBoost** | **6.5%** | **5.7%** | **3.4%** | **6.7%** | **6.4%** |

I then repeated the exact task faced today: forecasting all of Ramadan from nine weeks before it.

![Ramadan tests](images/ramadan_tests.png)

`scripts/check_no_leakage.py` changes every value after the forecast date and confirms that no forecast moves.

## What a retailer could do with this

- **Makkah:** plan stock and shifts for about 45% above normal from the first week of Ramadan, then 77% in the last ten days.
- **Madinah:** treat Hajj as a season of its own, since it lifts spending by 21%, twice the rate in Makkah.
- **Jeddah:** expect a peak before Eid and a drop of about 12% during it.

## Limits

- Card spending stands in for demand. It leaves out cash and online orders, and it covers all shops together.
- Four Ramadans and four Hajj seasons were tested, and only two Eid al-Fitr weeks counted as their own season. Treat the Eid figure with care.
- I added the average after seeing the two models' results. It also had the lowest error in each of the four Ramadan tests.
- Model settings were chosen once and not tuned, so tuning may improve them.
- Hijri dates follow the Umm al-Qura calendar. Moon sighting can shift Ramadan by a day.
- The tests use SAMA's latest figures, which can differ slightly from those first published.

## Run it

```bash
pip install -r requirements.txt
python scripts/01_prepare.py
python scripts/02_backtest.py          # about 2 minutes
python scripts/03_season_forecast.py
python scripts/04_report.py
python scripts/05_charts.py
```

| Folder | Contents |
|---|---|
| `scripts/` | Data preparation, the four models, tests and charts |
| `data/` | Raw files, the joined weekly series and the Hijri calendar features |
| `results/` | Every forecast and the score tables |
| `images/`, `fonts/` | Charts and their typeface (DM Sans, SIL Open Font License) |

## Data

Saudi Central Bank (SAMA), weekly point-of-sale transactions, through the KAPSARC Data Portal and SAMA's weekly reports. Exact sources and licences are in [`data/raw/SOURCES.md`](data/raw/SOURCES.md).

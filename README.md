# Drift-aware early warning of hazardous smog episodes in Lahore

CS4135 Data Science Technologies · Semester project · **Deliverables 1 and 2: data collection and EDA, model training and tuning**

The application (Deliverable 3) will warn 24 to 48 hours ahead when Lahore is likely to see a hazardous
PM2.5 episode. This repository holds everything for the first deliverable. It is the same repository as our
CS446 machine learning project.

**Team** (each member commits from their own GitHub account)

| Member                     
|HUZAIFA AHMAD F2024266231|
|HARIS FAROOQ F2024266218|
|AALEEN SHAKIR F2024266249|       
| Roles |  | Data engineering lead | scrapers and API collectors, raw data, cleaning notebook |
                               |  Modelling lead | feature selection, model training and tuning |
                                | Application lead | EDA and charts, Python backend, frontend, deployment |

## Deliverable 1 checklist (what the brief asks us to submit)

| Required | Where it is |
|---|---|
| 1. Scraper code | `scraper/` |
| 2. Raw scraped data | `data/raw/` (CSV files and the untouched API responses in `data/raw/json/`) |
| 3. Data cleaning notebook | `notebooks/01_cleaning.ipynb` |
| 4. EDA notebook | `notebooks/02_eda.ipynb` (Matplotlib, Seaborn and two interactive Plotly charts) |
| 5. Clean dataset | `data/clean/lahore_hourly_clean.csv` (and the labelled version `lahore_hourly_labeled.csv`) |

## Deliverable 2 checklist (model training and tuning)

| Required | Where it is |
|---|---|
| 1. Model training and tuning notebook | `notebooks/03_model_training.ipynb` |
| 2. Saved final model | `models/smog_24h.joblib`, `models/smog_48h.joblib` (settings and test scores in `models/model_card.json`) |
| 3. Comparison before and after tuning | table in section 8 of the notebook, and `reports/model_comparison_before_after_tuning.csv` |

The notebook covers: time-ordered split with a 48-hour gap, leakage checks, metric choice (PR-AUC, recall, F2, Brier) and why,
feature selection, three decisions compared (input set, scaling, missing-value handling), three models plus two baselines
(logistic regression, random forest, gradient boosting), grid/random search with time-series cross-validation, the locked test set,
and a limitations section (episode-by-episode warning lead time, errors by month, drift, when not to trust it).
Run it after notebooks 01 and 02: `jupyter nbconvert --to notebook --execute --inplace notebooks/03_model_training.ipynb`
(about 10 to 20 minutes; set the environment variable `SMOG_QUICK=1` for a faster, smaller search while testing).

## Data sources

| Source | What | How |
|---|---|---|
| Open-Meteo Air Quality API (CAMS) | hourly PM2.5, PM10, CO, NO2, SO2, O3, aerosol optical depth, dust, US AQI | API |
| Open-Meteo Historical Weather API | hourly temperature, humidity, pressure, wind speed and direction, rainfall | API |
| NASA FIRMS (VIIRS) | satellite fire detections within 400 km of Lahore | API, free map key |
| Punjab EPA dashboard | live readings of the Lahore stations | dynamic page: hidden requests found with a headless browser |

Permissions are recorded in `docs/robots_and_terms.md`.
Size: about 4 years of hourly data is roughly 35,000 rows with more than 20 columns, far above the
2,500-record and 8-feature minimums.

## How to run everything

```bash
pip install -r requirements.txt

# 1. Check what each source allows, then read the terms pages and fill in docs/robots_and_terms.md
python scraper/check_robots.py

# 2. Collect (a free FIRMS key: https://firms.modaps.eosdis.nasa.gov/api/map_key/)
export FIRMS_MAP_KEY=your_key            # PowerShell: $env:FIRMS_MAP_KEY="your_key"
python scraper/run_collection.py         # add --skip-firms to run without the key

# 3. Punjab EPA dashboard (only if robots.txt allows it)
playwright install chromium
python scraper/epa_discover.py           # finds the hidden data request
cp scraper/epa_config.example.json scraper/epa_config.json   # paste the endpoint URL into it
python scraper/collect_epa.py --loop 60  # one snapshot an hour, left running from now on

# 4. Clean and explore
cd notebooks
jupyter nbconvert --to notebook --execute --inplace 01_cleaning.ipynb
jupyter nbconvert --to notebook --execute --inplace 02_eda.ipynb
```

The notebooks run in order: `01_cleaning` reads `data/raw/` and writes `data/clean/`; `02_eda` reads the clean
file, writes charts to `reports/figures/` and the labelled dataset for Deliverable 2.
Fire features and EPA readings are optional: if those files are missing the notebooks still run without them.

## Key design decisions

- **Target built by us:** 1 if PM2.5 exceeds the hazard threshold at any hour in the next 24 h (and a 48 h version).
  The threshold is fixed in the EDA notebook after measuring how rare each EPA level is.
- **Time-ordered data:** the full hourly grid is rebuilt (missing hours become empty rows), so lags and
  "next 24 hours" are exact. Training will use the past and testing the future.
- **No leakage:** fire features use the previous day only; lags and rolling means look backwards;
  targets look forwards; partly-unknown futures are left empty, not set to 0; `us_aqi` is derived from PM2.5
  and is not an input.
- **Gaps:** up to 3 hours are interpolated (and flagged); longer gaps stay missing, for Deliverable 2 to handle.
- **Outliers:** checked with IQR and Z-score and kept, since extreme PM2.5 is the signal (see notebook 02).

## Limitations

- PM2.5 from CAMS is a model estimate for a grid cell, not a street-level sensor, and understates local peaks.
  The Punjab EPA station readings are the reality check, but only exist from the day collection started.
- The upwind-fire feature is a simple wedge facing the previous day's mean wind.

## Repository layout

```
scraper/     collectors, robots check, EPA discovery
data/raw/    collected data      data/clean/   cleaned and labelled data
notebooks/   01_cleaning, 02_eda
reports/figures/   saved charts (PNG and interactive HTML)
docs/        robots and terms record
models/      saved models (Deliverable 2)
tests/       make_standin_data.py: fake data used ONLY to test the notebooks; never submit it
```

Data from Open-Meteo is licensed CC BY 4.0: https://open-meteo.com/

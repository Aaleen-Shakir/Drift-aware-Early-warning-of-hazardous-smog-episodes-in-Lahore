# Drift-Aware Early Warning of Hazardous Smog Episodes in Lahore

CS446 Machine Learning / CS4135 Data Science Technologies.

## Run order
1. `pip install -r requirements.txt`
2. `python scraper/collect_lahore.py --firms-key YOUR_NASA_FIRMS_KEY`  (writes data/raw/)
3. Run `notebooks/05_extension.ipynb` (Restart & Run All), then `notebooks/06_error_analysis.ipynb`.
4. Results appear in `results/` (tables) and `results/figures/` (plots).

Deliverable 1 notebooks: `02_preprocessing.ipynb`, `03_replication.ipynb` (need the AQICN South Africa CSVs in `data/raw/`, not included; do not upload them).

## Data
Open-Meteo Air Quality (CAMS model data) and Archive weather (ERA5), NASA FIRMS VIIRS fires. PM2.5 here is model output, not station readings. Attribution: CAMS / Open-Meteo / NASA FIRMS. The `data/` folder is not uploaded to GitHub.

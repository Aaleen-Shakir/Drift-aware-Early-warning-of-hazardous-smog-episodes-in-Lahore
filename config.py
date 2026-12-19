"""Shared settings for all collectors.

Everything the group may want to change (dates, coordinates, paths) lives here.
Set the environment variable SMOG_DATA_DIR to redirect all reads and writes.
"""
import os
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get("SMOG_DATA_DIR", ROOT / "data"))
RAW_DIR = DATA_DIR / "raw"
JSON_DIR = RAW_DIR / "json"          # untouched API responses, kept for provenance
CLEAN_DIR = DATA_DIR / "clean"

# Lahore city centre
LAT, LON = 31.5497, 74.3436
TIMEZONE = "Asia/Karachi"            # both Open-Meteo calls use this, so hours line up

# Open-Meteo's CAMS air-quality archive starts in August 2022.
START_DATE = date(2022, 8, 1)
# The weather archive lags real time by a few days; stop a little short of today.
END_DATE = date.today() - timedelta(days=6)

AIR_VARS = [
    "pm2_5", "pm10", "carbon_monoxide", "nitrogen_dioxide", "sulphur_dioxide",
    "ozone", "aerosol_optical_depth", "dust", "us_aqi",
]
WEATHER_VARS = [
    "temperature_2m", "relative_humidity_2m", "surface_pressure",
    "wind_speed_10m", "wind_direction_10m", "precipitation",
]

# NASA FIRMS bounding box (west, south, east, north): about 400 km around Lahore,
# covering Pakistani Punjab and the Indian Punjab / Haryana burning areas.
FIRMS_BBOX = (70.0, 27.9, 78.7, 35.2)
FIRMS_MAX_KM = 400

# Politeness: pause between requests (seconds) and identify ourselves.
REQUEST_PAUSE = 1.0
USER_AGENT = ("UMT-CS4135-student-project/1.0 (non-commercial coursework; "
              "Lahore smog early warning)")

MIN_RECORDS, MIN_FEATURES = 2500, 8   # from the course brief


def ensure_dirs():
    for d in (RAW_DIR, JSON_DIR, CLEAN_DIR):
        d.mkdir(parents=True, exist_ok=True)

"""Collect satellite fire detections around Lahore from NASA FIRMS (VIIRS 375 m).

Needs a free MAP_KEY:  https://firms.modaps.eosdis.nasa.gov/api/map_key/
Put it in the environment variable FIRMS_MAP_KEY (never commit it to GitHub).

The area API returns at most 5 days per request, so we loop in 5-day windows.
Old windows use the archive product (VIIRS_SNPP_SP); the last ~3 months are not
yet in the archive, so those windows use near-real-time data (VIIRS_SNPP_NRT).

Output: data/raw/firms_viirs_raw.csv  (one row per fire detection, as delivered)
"""
import io
import os
import sys
from datetime import date, timedelta

import pandas as pd

import config as C
from http_util import get

BASE = "https://firms.modaps.eosdis.nasa.gov/api/area/csv"
NRT_CUTOFF_DAYS = 90


def collect(start=C.START_DATE, end=C.END_DATE):
    key = os.environ.get("FIRMS_MAP_KEY")
    if not key:
        sys.exit("Set FIRMS_MAP_KEY first (free key from the FIRMS website).")
    C.ensure_dirs()
    west, south, east, north = C.FIRMS_BBOX
    area = f"{west},{south},{east},{north}"
    frames, failed = [], []
    cur = start
    while cur <= end:
        days = min(5, (end - cur).days + 1)
        window_end = cur + timedelta(days=days - 1)
        recent = (date.today() - window_end).days < NRT_CUTOFF_DAYS
        source = "VIIRS_SNPP_NRT" if recent else "VIIRS_SNPP_SP"
        url = f"{BASE}/{key}/{source}/{area}/{days}/{cur.isoformat()}"
        try:
            r = get(url, pause=0.3)
            text = r.text.strip()
            if r.status_code != 200 or not text.lower().startswith("latitude"):
                raise ValueError(text[:120])
            if text.count("\n") > 0:                  # header plus >= 1 detection
                df = pd.read_csv(io.StringIO(text), dtype=str)
                df["source_product"] = source
                frames.append(df)
        except Exception as e:                        # keep going, report at the end
            failed.append((cur.isoformat(), str(e)[:100]))
        cur += timedelta(days=days)
    if frames:
        out = pd.concat(frames, ignore_index=True)
        out.to_csv(C.RAW_DIR / "firms_viirs_raw.csv", index=False)
        print(f"FIRMS: wrote {len(out):,} detections")
    else:
        print("FIRMS: no detections collected")
    if failed:
        print(f"FIRMS: {len(failed)} windows failed, first: {failed[0]}")
    return {"rows": sum(len(f) for f in frames), "failed_windows": len(failed)}


if __name__ == "__main__":
    collect()

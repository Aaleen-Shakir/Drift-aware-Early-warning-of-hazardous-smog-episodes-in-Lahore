"""Collect hourly air quality (CAMS) and weather for Lahore from Open-Meteo.

Both are free JSON APIs (non-commercial use, CC BY 4.0, credit Open-Meteo).
We request half-year chunks, so a full history is only a handful of calls
(the free limit is 10,000 calls a day).

Outputs
  data/raw/json/openmeteo_{air,weather}_<start>_<end>.json   untouched responses
  data/raw/openmeteo_air_quality_lahore.csv                   flattened hourly rows
  data/raw/openmeteo_weather_lahore.csv
"""
import json
from datetime import date, timedelta

import pandas as pd

import config as C
from http_util import get

AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_URL = "https://archive-api.open-meteo.com/v1/archive"


def chunks(start: date, end: date, days: int = 183):
    cur = start
    while cur <= end:
        nxt = min(cur + timedelta(days=days - 1), end)
        yield cur, nxt
        cur = nxt + timedelta(days=1)


def fetch(kind, url, variables, start, end):
    params = {
        "latitude": C.LAT, "longitude": C.LON,
        "hourly": ",".join(variables),
        "start_date": start.isoformat(), "end_date": end.isoformat(),
        "timezone": C.TIMEZONE,
    }
    r = get(url, params=params)
    if r.status_code != 200:
        print(f"  ! {kind} {start}..{end}: HTTP {r.status_code} {r.text[:150]}")
        return None
    payload = r.json()
    (C.JSON_DIR / f"openmeteo_{kind}_{start}_{end}.json").write_text(json.dumps(payload))
    hourly = payload.get("hourly", {})
    df = pd.DataFrame(hourly)
    units = payload.get("hourly_units", {})
    return df, units


def collect(kind, url, variables, start, end, out_name):
    frames, units = [], {}
    for s, e in chunks(start, end):
        print(f"{kind}: {s} -> {e}")
        res = fetch(kind, url, variables, s, e)
        if res is None:
            continue
        df, u = res
        frames.append(df)
        units.update(u)
    if not frames:
        print(f"No {kind} data collected.")
        return None
    out = pd.concat(frames, ignore_index=True)
    out.to_csv(C.RAW_DIR / out_name, index=False)
    print(f"  wrote {out_name}: {len(out):,} rows")
    return {"rows": len(out), "units": units}


def main(start=C.START_DATE, end=C.END_DATE):
    C.ensure_dirs()
    log = {}
    log["air"] = collect("air", AIR_URL, C.AIR_VARS, start, end,
                         "openmeteo_air_quality_lahore.csv")
    log["weather"] = collect("weather", WEATHER_URL, C.WEATHER_VARS, start, end,
                             "openmeteo_weather_lahore.csv")
    return log


if __name__ == "__main__":
    main()

"""Run every collector and report whether the brief's minimums are met.

    export FIRMS_MAP_KEY=your_key      (Windows PowerShell: $env:FIRMS_MAP_KEY="your_key")
    python scraper/run_collection.py

Pass --skip-firms if you have no key yet. The Punjab EPA dashboard is separate
(epa_discover.py then collect_epa.py) because its endpoint has to be found by hand.
"""
import argparse
import json
import os
from datetime import datetime, timezone

import config as C
import collect_open_meteo
import collect_firms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-firms", action="store_true")
    a = ap.parse_args()
    C.ensure_dirs()
    log = {"started_utc": datetime.now(timezone.utc).isoformat(),
           "start_date": str(C.START_DATE), "end_date": str(C.END_DATE)}
    log["open_meteo"] = collect_open_meteo.main()
    if a.skip_firms or not os.environ.get("FIRMS_MAP_KEY"):
        print("Skipping FIRMS (no key or --skip-firms).")
        log["firms"] = "skipped"
    else:
        log["firms"] = collect_firms.collect()
    air = (log["open_meteo"].get("air") or {}).get("rows", 0)
    n_feat = len(C.AIR_VARS) + len(C.WEATHER_VARS)
    log["meets_minimums"] = air >= C.MIN_RECORDS and n_feat >= C.MIN_FEATURES
    log["hourly_records"], log["raw_variables"] = air, n_feat
    (C.RAW_DIR / "collection_log.json").write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=2))
    if not log["meets_minimums"]:
        print("\nBelow the minimum of 2500 records / 8 features: tell the teacher before going on.")


if __name__ == "__main__":
    main()

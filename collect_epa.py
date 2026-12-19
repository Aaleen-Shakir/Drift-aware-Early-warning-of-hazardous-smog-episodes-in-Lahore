"""Step 2 for the Punjab EPA dashboard: poll the endpoint found by epa_discover.py.

Create scraper/epa_config.json (copy epa_config.example.json) once you know the
request. Each run saves ONE timestamped snapshot of the station readings as it
was served. Schedule it hourly (cron, Task Scheduler, or a GitHub Actions
cron) from the day the proposal was approved. Readings are environmental
measurements, no personal data.

    python scraper/collect_epa.py            # one snapshot
    python scraper/collect_epa.py --loop 60  # one snapshot every 60 minutes

Raw output:   data/raw/epa/snapshot_<UTC timestamp>.json
Flat output:  data/raw/epa_snapshots.csv  (rebuilt from all snapshots by --flatten)
"""
import argparse
import json
import time
from datetime import datetime, timezone

import pandas as pd

import config as C
from http_util import get

CFG = C.ROOT / "scraper" / "epa_config.json"


def snapshot():
    if not CFG.exists():
        raise SystemExit("Missing scraper/epa_config.json. Run epa_discover.py first, "
                         "then copy epa_config.example.json and fill it in.")
    cfg = json.loads(CFG.read_text())
    r = get(cfg["endpoint"], params=cfg.get("params"), pause=2.0)
    r.raise_for_status()
    d = C.RAW_DIR / "epa"
    d.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (d / f"snapshot_{stamp}.json").write_text(r.text)
    print("saved snapshot", stamp)


def find_records(obj, key):
    """Return the list of station dicts, whatever the nesting (key = optional path)."""
    if key:
        for part in key.split("."):
            obj = obj[part]
        return obj
    if isinstance(obj, list):
        return obj
    for v in obj.values():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            return v
    raise ValueError("no list of records found; set records_path in epa_config.json")


def flatten():
    cfg = json.loads(CFG.read_text()) if CFG.exists() else {}
    rows = []
    for f in sorted((C.RAW_DIR / "epa").glob("snapshot_*.json")):
        stamp = f.stem.replace("snapshot_", "")
        data = json.loads(f.read_text())
        recs = find_records(data, cfg.get("records_path"))
        df = pd.json_normalize(recs)
        df.insert(0, "snapshot_utc", stamp)
        rows.append(df)
    if rows:
        out = pd.concat(rows, ignore_index=True)
        out.to_csv(C.RAW_DIR / "epa_snapshots.csv", index=False)
        print(f"wrote epa_snapshots.csv: {len(out):,} rows from {len(rows)} snapshots")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--loop", type=int, help="minutes between snapshots")
    ap.add_argument("--flatten", action="store_true", help="only rebuild the CSV")
    a = ap.parse_args()
    if a.flatten:
        flatten()
    elif a.loop:
        while True:
            snapshot()
            flatten()
            time.sleep(a.loop * 60)
    else:
        snapshot()
        flatten()

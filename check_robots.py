"""Read each source's robots.txt and record what it allows.

Run this BEFORE collecting and keep the output: the proposal says the group
records the robots.txt result for every source. Terms of service are human
text, so the script prints the URLs to read; write your reading in
docs/robots_and_terms.md.

Output: docs/robots_check.json
"""
import json
from datetime import datetime, timezone
from urllib import robotparser
from urllib.parse import urlparse

import requests

import config as C

TARGETS = {
    "Punjab EPA dashboard": ["https://aqi.punjab.gov.pk/"],
    "Open-Meteo air quality API": ["https://air-quality-api.open-meteo.com/v1/air-quality"],
    "Open-Meteo archive API": ["https://archive-api.open-meteo.com/v1/archive"],
    "NASA FIRMS API": ["https://firms.modaps.eosdis.nasa.gov/api/area/csv/"],
}
TERMS = {
    "Open-Meteo": "https://open-meteo.com/en/terms",
    "NASA FIRMS": "https://www.earthdata.nasa.gov/earth-observation-data/data-use-policy",
    "Punjab EPA": "https://aqi.punjab.gov.pk/  (look for terms or a data notice on the page)",
}


def check(url):
    p = urlparse(url)
    robots_url = f"{p.scheme}://{p.netloc}/robots.txt"
    try:
        r = requests.get(robots_url, timeout=30, headers={"User-Agent": C.USER_AGENT})
    except requests.RequestException as e:
        return {"robots_url": robots_url, "status": f"unreachable: {e!r}"}
    rec = {"robots_url": robots_url, "http_status": r.status_code}
    if r.status_code == 200:
        rp = robotparser.RobotFileParser()
        rp.parse(r.text.splitlines())
        rec["allowed_for_our_user_agent"] = rp.can_fetch(C.USER_AGENT, url)
        rec["allowed_for_any_agent"] = rp.can_fetch("*", url)
        rec["crawl_delay"] = rp.crawl_delay("*")
        rec["robots_txt_excerpt"] = r.text[:600]
    elif r.status_code == 404:
        rec["note"] = "No robots.txt (404): nothing disallowed, but terms of service still apply."
    return rec


def main():
    out = {"checked_at": datetime.now(timezone.utc).isoformat(), "robots": {}, "terms_to_read": TERMS}
    for name, urls in TARGETS.items():
        out["robots"][name] = {u: check(u) for u in urls}
        print(name, "->", json.dumps(out["robots"][name], indent=2)[:600])
    path = C.ROOT / "docs" / "robots_check.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out, indent=2))
    print(f"\nSaved {path}. Now read the terms pages and fill in docs/robots_and_terms.md")


if __name__ == "__main__":
    main()

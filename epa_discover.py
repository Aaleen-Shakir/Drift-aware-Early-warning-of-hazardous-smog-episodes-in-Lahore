"""Step 1 for the Punjab EPA dashboard: find the hidden requests behind the page.

The dashboard fills in its readings with JavaScript, so the HTML itself has no
numbers. This script opens the page in a headless browser, logs every JSON
response the page loads, and saves them so you can pick the one that holds the
station readings (look for PM2.5 and station names).

Only run it if robots.txt allows (check_robots.py). It makes one page load,
bypasses no logins or CAPTCHAs.

    pip install playwright && playwright install chromium
    python scraper/epa_discover.py

Output: data/raw/epa_discovery/*.json and data/raw/epa_discovery/index.json
Then copy the right URL into scraper/epa_config.json (see collect_epa.py).
"""
import json
import re
import time

from playwright.sync_api import sync_playwright

import config as C

URL = "https://aqi.punjab.gov.pk/"


def main():
    out = C.RAW_DIR / "epa_discovery"
    out.mkdir(parents=True, exist_ok=True)
    found = []

    def on_response(resp):
        ctype = resp.headers.get("content-type", "")
        if resp.request.resource_type in ("xhr", "fetch") or "json" in ctype:
            try:
                body = resp.text()
            except Exception:
                return
            idx = len(found)
            fname = f"response_{idx:02d}.json"
            (out / fname).write_text(body)
            found.append({"file": fname, "url": resp.url, "status": resp.status,
                          "method": resp.request.method, "bytes": len(body),
                          "mentions_pm25": bool(re.search(r"pm\s*2\.?5", body, re.I))})

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(user_agent=C.USER_AGENT)
        page.on("response", on_response)
        page.goto(URL, wait_until="networkidle", timeout=90_000)
        time.sleep(5)
        browser.close()

    (out / "index.json").write_text(json.dumps(found, indent=2))
    print(f"Captured {len(found)} data responses. Likely candidates (mention PM2.5):")
    for f in found:
        if f["mentions_pm25"]:
            print(" ", f["method"], f["url"], f"({f['bytes']} bytes) -> {f['file']}")
    if not any(f["mentions_pm25"] for f in found):
        print("  none flagged; open data/raw/epa_discovery/index.json and inspect by hand")


if __name__ == "__main__":
    main()

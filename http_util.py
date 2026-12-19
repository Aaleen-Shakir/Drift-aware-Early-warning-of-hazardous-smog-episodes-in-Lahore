"""Small HTTP helper: one polite session with retries and back-off."""
import time
import requests
from config import USER_AGENT, REQUEST_PAUSE

_session = requests.Session()
_session.headers.update({"User-Agent": USER_AGENT})


def get(url, params=None, retries=4, timeout=60, pause=REQUEST_PAUSE):
    """GET with exponential back-off on 429/5xx. Raises on final failure."""
    last = None
    for attempt in range(retries):
        try:
            r = _session.get(url, params=params, timeout=timeout)
            if r.status_code == 429 or r.status_code >= 500:
                last = f"HTTP {r.status_code}: {r.text[:200]}"
                time.sleep(5 * 2 ** attempt)
                continue
            time.sleep(pause)
            return r
        except requests.RequestException as e:   # network hiccup
            last = repr(e)
            time.sleep(5 * 2 ** attempt)
    raise RuntimeError(f"GET {url} failed after {retries} tries: {last}")

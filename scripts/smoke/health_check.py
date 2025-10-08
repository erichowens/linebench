import os, sys
from datetime import datetime
import requests
from tenacity import retry, stop_after_delay, wait_exponential
from dotenv import load_dotenv

load_dotenv()
URL = os.environ.get("APP_HEALTHCHECK_URL") or "http://127.0.0.1:8000/api/health"
TOKEN = os.environ.get("SMOKE_AUTH_TOKEN", "")
headers = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}

@retry(stop=stop_after_delay(90), wait=wait_exponential(multiplier=1, min=1, max=10))
def check():
    r = requests.get(URL, headers=headers, timeout=5)
    if r.status_code not in (200, 204):
        raise RuntimeError(f"Unexpected status {r.status_code}: {r.text[:200]}")
    return r

if __name__ == "__main__":
    print(f"[{datetime.utcnow().isoformat()}Z] Checking health at {URL}")
    try:
        resp = check()
        print(f"OK: {resp.status_code}")
    except Exception as e:
        print(f"FAIL: {e}", file=sys.stderr)
        sys.exit(1)
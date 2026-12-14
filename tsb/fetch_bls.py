"""Pull BLS SOII series for the verticals through the public BLS API v1 (no key, no login).

v1 limits: 25 series per request, 10 years per request, 25 requests per day per IP.
Every response is saved verbatim to data/raw/ so the analysis reruns offline.
"""
import json
import sys
import time
import subprocess
from pathlib import Path

from tsb.verticals import (VERTICALS, RATE_DTYPE, CASE_TRC, CASE_DART, CASE_DAFW,
                           CASE_RSE_TRC, AREA_US_PRIVATE, AREA_NY_PRIVATE, series_id)

API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"


def wanted_series():
    out = []
    for key, (ss, ind, *_rest) in VERTICALS.items():
        out.append(series_id(ss, ind, RATE_DTYPE[0], CASE_TRC))
        out.append(series_id(ss, ind, RATE_DTYPE[0], CASE_DART))
        out.append(series_id(ss, ind, RATE_DTYPE[0], CASE_DAFW))
        out.append(series_id(ss, ind, RATE_DTYPE[0], CASE_RSE_TRC))
        for size in (1, 2, 3, 4):
            out.append(series_id(ss, ind, RATE_DTYPE[size], CASE_TRC))
    # New York private industry, sector level and a few verticals (state tables are coarser)
    for key in ("all_private", "construction", "specialty_trades", "full_service_rest",
                "temp_staffing", "landscaping", "security_guards", "home_health"):
        ss, ind, *_ = VERTICALS[key]
        out.append(series_id(ss, ind, RATE_DTYPE[0], CASE_TRC, AREA_NY_PRIVATE))
        out.append(series_id(ss, ind, RATE_DTYPE[0], CASE_DART, AREA_NY_PRIVATE))
    return out


def post(ids, start, end):
    # curl, not urllib: it uses the system certificate store on macOS
    body = json.dumps({"seriesid": ids, "startyear": str(start), "endyear": str(end)})
    r = subprocess.run(["curl", "-sS", "-X", "POST", "-H", "Content-Type: application/json",
                        "-d", body, API], capture_output=True, text=True, check=True, timeout=120)
    return json.loads(r.stdout)


def main(start=2016, end=2025):
    RAW.mkdir(parents=True, exist_ok=True)
    ids = wanted_series()
    done = set()
    for f in RAW.glob("batch_*.json"):
        d = json.loads(f.read_text())
        for s in d.get("Results", {}).get("series", []):
            done.add(s["seriesID"])
    todo = [i for i in ids if i not in done]
    print(f"{len(ids)} series wanted, {len(todo)} to fetch")
    n = len(list(RAW.glob("batch_*.json")))
    for k in range(0, len(todo), 25):
        chunk = todo[k:k + 25]
        d = post(chunk, start, end)
        if d.get("status") != "REQUEST_SUCCEEDED":
            print("stopped:", d.get("status"), d.get("message"))
            sys.exit(1)
        (RAW / f"batch_{n:02d}.json").write_text(json.dumps(d, indent=1))
        n += 1
        print(f"batch {n}: {len(chunk)} series")
        time.sleep(2)


if __name__ == "__main__":
    main()

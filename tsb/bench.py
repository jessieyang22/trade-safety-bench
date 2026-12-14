"""Load the saved BLS SOII pulls and answer benchmark questions offline."""
import glob
import json
from functools import lru_cache
from pathlib import Path

from tsb.verticals import (VERTICALS, SIZE_CLASSES, RATE_DTYPE, CASE_TRC, CASE_DART, CASE_DAFW, CASE_RSE_TRC,
                           AREA_US_PRIVATE, AREA_NY_PRIVATE, series_id)

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CASES = {"trc": CASE_TRC, "dart": CASE_DART, "dafw": CASE_DAFW}
AREAS = {"US": AREA_US_PRIVATE, "NY": AREA_NY_PRIVATE}


@lru_cache(maxsize=1)
def load(raw_dir=str(RAW)):
    """series_id -> {year:int -> value:float}. Blank or '-' values are dropped."""
    out = {}
    for f in sorted(glob.glob(str(Path(raw_dir) / "batch_*.json"))):
        d = json.loads(Path(f).read_text())
        for s in d["Results"]["series"]:
            vals = {}
            for x in s["data"]:
                try:
                    vals[int(x["year"])] = float(x["value"])
                except ValueError:
                    pass
            out[s["seriesID"]] = vals
    return out


def rate(vertical, year, case="trc", size=0, area="US"):
    """Published SOII rate per 100 FTE, or None if BLS did not publish it."""
    ss, ind, *_ = VERTICALS[vertical]
    sid = series_id(ss, ind, RATE_DTYPE[size], CASES[case], AREAS[area])
    return load().get(sid, {}).get(year)


def rse(vertical, year):
    """Relative standard error (percent) of the all-size national TRC rate."""
    ss, ind, *_ = VERTICALS[vertical]
    return load().get(series_id(ss, ind, RATE_DTYPE[0], CASE_RSE_TRC), {}).get(year)


def rate_ci(vertical, year, z=1.96):
    """Approximate 95% sampling interval for the national TRC rate, from the BLS RSE."""
    r, e = rate(vertical, year), rse(vertical, year)
    if r is None or e is None:
        return None
    half = z * r * e / 100.0
    return (max(0.0, r - half), r + half)


def pooled(vertical, years, case="trc", size=0, area="US"):
    """Mean of the published annual rates over `years` (skips unpublished years).
    Returns (mean, n_years_used)."""
    vals = [v for y in years if (v := rate(vertical, y, case, size, area)) is not None]
    if not vals:
        return None, 0
    return sum(vals) / len(vals), len(vals)


def size_class_for(employees):
    if employees <= 10:
        return 1
    if employees <= 49:
        return 2
    if employees <= 249:
        return 3
    if employees <= 999:
        return 4
    return 5

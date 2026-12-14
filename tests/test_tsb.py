import math

from tsb import bench
from tsb.client import (Client, YearRecord, clean_years_needed, poisson_cdf, poisson_rate_ci,
                        poisson_sf, score)
from tsb.verticals import series_id


def test_series_id_layout():
    # Published BLS example layout: ISU + supersector(3) + industry(6) + dtype + case + area(3)
    assert series_id("000", "000000", "3", "1") == "ISU00000000031100"
    assert series_id("CON", "238160", "3", "1", "136") == "ISUCON23816031136"


def test_known_published_values():
    # Spot checks against BLS SOII: private industry TRC rate 2.3 in 2024, 2.4 in 2023
    assert bench.rate("all_private", 2024) == 2.3
    assert bench.rate("all_private", 2023) == 2.4
    # BLS TED 2023 size table: 1-10 = 1.0, 11-49 = 2.1, 50-249 = 3.1, 250-999 = 2.8
    assert [bench.rate("all_private", 2023, size=s) for s in (1, 2, 3, 4)] == [1.0, 2.1, 3.1, 2.8]


def test_poisson_basics():
    assert math.isclose(poisson_cdf(0, 1.0), math.exp(-1))
    assert math.isclose(poisson_cdf(3, 2.0) + poisson_sf(4, 2.0), 1.0)
    assert poisson_sf(0, 5.0) == 1.0


def test_garwood_ci_matches_tables():
    # Exact Poisson 95% CI for k=0 is (0, 3.689); for k=6 is (2.202, 13.06), on a 200,000-hour base
    lo, hi = poisson_rate_ci(0, 200_000)
    assert lo == 0 and abs(hi - 3.689) < 0.01
    lo, hi = poisson_rate_ci(6, 200_000)
    assert abs(lo - 2.202) < 0.01 and abs(hi - 13.06) < 0.02


def test_clean_years_needed():
    # 10 FTE at rate 3.0 -> 0.3 expected cases a year -> ln(20)/0.3 = 9.99 years
    assert abs(clean_years_needed(3.0, 10) - math.log(20) / 0.3) < 1e-9


def test_score_flags_big_clean_account_but_not_small_one():
    small = Client("s", "roofing", 8, "NY", [YearRecord(y, 16000, 0) for y in (2023, 2024, 2025)])
    big = Client("b", "security_guards", 120, "US", [YearRecord(y, 240000, 0) for y in (2023, 2024, 2025)])
    assert all(p["verdict"].startswith("not distinguishable") for p in score(small)["peers"])
    assert score(big)["peers"][0]["verdict"].startswith("better")


def test_ny_fallback_uses_specialty_trades_for_238():
    c = Client("x", "roofing", 8, "NY", [YearRecord(2025, 16000, 1)])
    labels = [p["peer"] for p in score(c)["peers"]]
    assert "New York, Specialty trade contractors" in labels

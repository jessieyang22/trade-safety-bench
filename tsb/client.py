"""Score one client's OSHA 300A history against SOII peers.

The math a broker needs for a small account:
  * TRIR = recordable cases x 200,000 / hours worked (OSHA formula).
  * Expected cases at the peer rate = peer_rate x hours / 200,000.
  * Exact Poisson tail: if this client were exactly average, how often would it
    show this few (or this many) cases? A low tail probability is real evidence,
    a high one means "a clean record, but not yet proof".
"""
import math
from dataclasses import dataclass, field

from tsb import bench

FTE_HOURS = 2000  # BLS SOII base: 100 FTE x 40 h x 50 wk = 200,000 h


def poisson_cdf(k, mu):
    """P(X <= k) for X ~ Poisson(mu)."""
    if mu <= 0:
        return 1.0
    term = math.exp(-mu)
    total = term
    for i in range(1, k + 1):
        term *= mu / i
        total += term
    return min(1.0, total)


def poisson_sf(k, mu):
    """P(X >= k)."""
    return 1.0 if k <= 0 else 1.0 - poisson_cdf(k - 1, mu)


def poisson_rate_ci(k, hours, alpha=0.05):
    """Exact (Garwood) CI for a rate per 200,000 hours, solved by bisection on the Poisson CDF."""
    scale = 200_000 / hours

    def solve(target_fn, lo, hi):
        for _ in range(200):
            mid = (lo + hi) / 2
            if target_fn(mid):
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2

    lower = 0.0 if k == 0 else solve(lambda mu: poisson_sf(k, mu) >= alpha / 2, 0.0, k + 50.0)
    upper = solve(lambda mu: poisson_cdf(k, mu) <= alpha / 2, 0.0, k * 3 + 50.0)
    return lower * scale, upper * scale


@dataclass
class YearRecord:
    year: int
    hours: float
    recordables: int
    dart_cases: int = 0


@dataclass
class Client:
    name: str
    vertical: str
    employees: int
    state: str = "US"
    years: list = field(default_factory=list)


def clean_years_needed(peer_rate, employees, p=0.05, hours_per_fte=FTE_HOURS):
    """Years of zero recordables before 'zero' is unlikely (< p) for an exactly average peer."""
    mu_per_year = peer_rate * employees * hours_per_fte / 200_000
    if mu_per_year <= 0:
        return math.inf
    return math.log(1 / p) / mu_per_year


def score(client, benchmark_years=range(2021, 2026)):
    hours = sum(y.hours for y in client.years)
    k = sum(y.recordables for y in client.years)
    kd = sum(y.dart_cases for y in client.years)
    trir = k * 200_000 / hours
    dart = kd * 200_000 / hours
    size = bench.size_class_for(client.employees)

    peers = {}
    peers["national, all sizes"] = bench.pooled(client.vertical, benchmark_years)
    peers["national, same size class"] = bench.pooled(client.vertical, benchmark_years, size=size)
    if client.state == "NY":
        # State tables are coarser: use the vertical if NY publishes it, else its sector
        # State tables are coarser: try the vertical, then specialty trades (238xxx), then the sector
        ss, ind, *_ = bench.VERTICALS[client.vertical]
        chain = [client.vertical]
        if ind.startswith("238"):
            chain.append("specialty_trades")
        chain.append("construction" if ss == "CON" else "all_private")
        for key in chain:
            r, n = bench.pooled(key, benchmark_years, area="NY")
            if n >= 3:  # need most of the window published
                peers[f"New York, {bench.VERTICALS[key][2]}"] = (r, n)
                break

    rows = []
    for label, (r, n) in peers.items():
        if r is None:
            rows.append({"peer": label, "peer_trir": None})
            continue
        mu = r * hours / 200_000
        p_low = poisson_cdf(k, mu)   # this few cases or fewer, if exactly average
        p_high = poisson_sf(k, mu)   # this many or more
        if p_low < 0.05:
            verdict = "better than peers (evidence holds)"
        elif p_high < 0.05:
            verdict = "worse than peers"
        else:
            verdict = "not distinguishable from peers yet"
        rows.append({"peer": label, "peer_trir": round(r, 2), "years_published": n,
                     "expected_cases": round(mu, 2), "actual_cases": k,
                     "p_this_few_if_average": round(p_low, 3), "p_this_many_if_average": round(p_high, 3),
                     "ratio_to_peer": round(trir / r, 2) if r else None, "verdict": verdict,
                     "clean_years_needed": round(clean_years_needed(r, client.employees), 1)})
    lo, hi = poisson_rate_ci(k, hours)
    return {"client": client.name, "vertical": client.vertical, "employees": client.employees,
            "size_class": bench.SIZE_CLASSES[size],
            "hours": hours, "recordables": k, "trir": round(trir, 2), "trir_95ci": (round(lo, 2), round(hi, 2)),
            "dart": round(dart, 2), "peers": rows}

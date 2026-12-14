# trade-safety-bench

Size-matched, state-aware injury-rate benchmarks for small-business workers' comp submissions, built from public BLS data for the verticals an AI-native brokerage like [Fernstone](https://www.fernstone.com) serves.

## The company

Fernstone (YC Fall 2025, New York City) is an AI-native insurance brokerage that pairs AI with licensed brokers to place complex commercial insurance faster and on better terms. Its YC profile says it manages risk for 500+ businesses in construction, security, and the trades ([YC profile](https://www.ycombinator.com/companies/fernstone)). Its site lists verticals from roofing, plumbing, excavation, landscaping, pest control, and security to bars, hotels, bodegas, fitness studios, tattoo parlors, home health, childcare, and staffing, and promises "continuous monitoring to make sure you're never overpaying" ([fernstone.com](https://www.fernstone.com), read 2026-12-13).

## The problem

When a broker markets a small account, one of the first things a workers' comp underwriter looks at is the loss story: how often people get hurt, compared with peers. The usual shortcut is "the client's injury rate (TRIR) is below the industry average." For the accounts Fernstone writes, that shortcut has three holes, and all three can be measured with free public data.

1. **Wrong peer group by size.** BLS publishes injury rates by establishment size. Small shops report far lower rates than the all-size industry figure, so an 8-person roofer compared with "all roofers" looks better than it is relative to other 8-person roofers.
2. **Wrong peer group by state.** New York's private-industry rates run well below the national ones, so a New York contractor benchmarked nationally also gets flattered.
3. **Too few hours to say anything.** A 10-person firm works about 20,000 hours a year. One recordable case moves its TRIR from 0 to 10. A few clean years at that size is what an exactly average firm usually shows anyway.

## What I built

- `tsb/fetch_bls.py` pulls 232 BLS Survey of Occupational Injuries and Illnesses (SOII) series through the public BLS API v1 (no key, no login) for 25 Fernstone verticals plus reference rows, 2016 to 2025: total recordable (TRC), DART, and days-away rates, the BLS relative standard error, rates for size classes 1-10, 11-49, 50-249, and 250-999 employees, and New York private-industry rates where BLS publishes them. Raw responses are saved in `data/raw/` so everything reruns offline.
- `tsb/verticals.py` maps each vertical on Fernstone's site to the closest SOII industry code, with a note wherever a parent code had to stand in (for example tattoo parlors roll up into Personal care services, 812100).
- `tsb/client.py` scores one account's OSHA 300A history (hours, recordables, DART cases by year) against three peer sets: national all sizes, national same size class, and New York (same industry if published, else specialty trades for 238xxx contractors, else the sector). For each it gives the expected case count, the exact Poisson probability that an exactly average peer shows this few or this many cases, a verdict (better, worse, or not distinguishable yet), an exact Garwood 95% range on the client's own TRIR, and how many zero-claim years it would take before "no claims" is real evidence at 95%.
- `tsb/analyze.py` builds the cross-vertical table in `out/vertical_table.csv`.
- `tsb/cli.py` prints a short note per client that a broker could paste into a submission.

## How to run

```bash
python3 -m tsb.fetch_bls          # optional, data/raw/ is already committed
python3 -m tsb.analyze            # writes out/vertical_table.csv and out/summary.json
python3 -m tsb.cli examples/sample_clients.json
python3 -m pytest -q tests        # 7 tests
```

Python 3.10+ standard library only (pytest for the tests). The fetcher shells out to curl.

## Results

All rates are cases per 100 full-time workers (200,000 hours). "2021-25 mean" is the simple mean of the published annual BLS rates for 2021 to 2025. "1-10 / all" is the ratio of the 1-10 employee rate to the all-size rate, summed over only the years BLS published both (the number of years is in brackets). "Clean years, 10 emp" is ln(20) divided by the expected annual cases for a 10-person firm working 2,000 hours per person at the 2021-25 mean rate.

| Fernstone vertical | SOII industry (code) | TRIR 2021-25 mean | TRIR 1-10 emp | 1-10 / all | Largest yearly swing | Clean years, 10 emp |
|---|---|---|---|---|---|---|
| Roofing | Roofing contractors (238160) | 3.24 | 1.6 | 0.45 (3y) | 29% | 9.2 |
| Plumbing | Plumbing, HVAC contractors (238220) | 3.08 | n/p | n/p | 11% | 9.7 |
| Excavators | Site preparation (238910) | 1.64 | 1.23 | 0.73 (3y) | 21% | 18.3 |
| Fire and life safety | Electrical contractors (238210) | 1.76 | 1.0 | 0.57 (5y) | 25% | 17.0 |
| General contractors | Nonresidential building (236200) | 1.64 | 1.1 | 0.69 (1y) | 42% | 18.3 |
| Contractors | Residential building (236100) | 2.24 | n/p | n/p | 26% | 13.4 |
| Contractors | Specialty trade contractors (238000) | 2.48 | 1.42 | 0.57 (5y) | 8% | 12.1 |
| Landscaping | Landscaping services (561730) | 2.98 | 0.9 | 0.38 (1y) | 20% | 10.1 |
| Pool care, snow removal | Other services to buildings (561790) | 1.97 | n/p | n/p | 58% | 15.2 |
| Pest control | Exterminating and pest control (561710) | 2.80 | n/p | n/p | 48% | 10.7 |
| Security | Security guards and patrol (561612) | 1.30 | n/p | n/p | 27% | 23.0 |
| Fire and life safety | Security systems services (561620) | 1.58 | n/p | n/p | 79% | 19.0 |
| Self-storage | Mini-warehouse lessors (531130) | 2.13 | 4.0 | 1.18 (1y) | 127% | 14.0 |
| Garage, fleet repair | Automotive repair (811100) | 1.96 | n/p | n/p | 5% | 15.3 |
| Staffing | Temporary help services (561320) | 0.72 | 0.38 | 0.52 (4y) | 43% | 41.6 |
| Bars and restaurants | Full-service restaurants (722511) | 2.14 | 0.3 | 0.14 (2y) | 9% | 14.0 |
| Bars and restaurants | Limited-service restaurants (722513) | 2.70 | 0.72 | 0.28 (4y) | 13% | 11.1 |
| Bars, nightlife | Drinking places (722400) | 1.12 | n/p | n/p | 46% | 26.7 |
| Hotels | Hotels and motels (721110) | 4.08 | 0.85 | 0.20 (2y) | 7% | 7.3 |
| Corner stores and bodegas | Grocery and convenience (445100) | 4.50 | 1.1 | 0.27 (2y) | 25% | 6.7 |
| Fitness studios | Fitness centers (713940) | 1.80 | n/p | n/p | 11% | 16.6 |
| Tattoo parlors | Personal care services (812100) | 0.40 | 0.4 | 0.80 (2y) | 33% | 74.9 |
| Home health care | Home health care (621600) | 2.06 | n/p | n/p | 20% | 14.5 |
| Childcare | Child care services (624400) | 1.92 | 1.3 | 0.70 (3y) | 11% | 15.6 |
| Residential care | CCRCs and assisted living (623300) | 6.48 | 2.4 | 0.44 (1y) | 20% | 4.6 |
| Reference | All private industry | 2.48 | 1.0 | 0.40 (5y) | 11% | 12.1 |
| Reference | Construction sector | 2.28 | 1.46 | 0.64 (5y) | 9% | 13.1 |

n/p means BLS did not publish that cell (it suppresses cells that fail its reliability tests).

**Finding 1, size.** In the 7 verticals where BLS published the 1-10 employee rate in at least 3 of the 5 years, small shops ran at 0.28 to 0.73 times the all-size rate (median 0.57). For roofing it is 0.45, which means a 1-10 person roofer with a TRIR of 2.0 sits about 38% under the all-size roofing average of 3.24 but about 25% over the 1-10 roofer average of 1.6.

**Finding 2, New York.** Over 2021-25, New York private industry averaged a TRIR of 2.06 against 2.48 nationally (17% lower), construction 1.66 against 2.28 (27% lower), and specialty trades 1.90 against 2.48 (23% lower). A New York contractor benchmarked against national tables gets a second, separate boost.

**Finding 3, exposure.** At the all-size rates, a 10-person account needs a median of 14.5 zero-claim years (range 4.6 to 74.9 across the 25 verticals) before a clean record is unlikely (under 5%) for an exactly average firm. For an 8-person roofer measured against 1-10 roofers it is 23.4 years. Three clean years at that size is what an average 8-person roofer shows 46% of the time against the national all-size rate and 63% of the time against New York specialty trades.

**Finding 4, noise in the benchmark itself.** The median vertical's all-size TRIR moved by up to 25% between two adjacent years in 2021-25, and the 2025 BLS relative standard error runs from 1.6% (grocery and convenience) to 53% (self-storage). That is why the scorer uses a 5-year mean and reports how many years went into it.

### Sample run (hypothetical accounts, `out/sample_run.md`)

The four accounts in `examples/sample_clients.json` are made up for illustration. The tool says a 120-guard security firm with zero cases in 3 years (720,000 hours) is genuinely better than peers (an average firm shows zero only 1% of the time), a 25-person New York plumbing shop with 6 cases in 3 years is worse (3% tail against national, under 1% against New York), and an 8-person New York roofer with 3 clean years and a 40-person landscaper with 2 cases are not distinguishable from peers yet.

## How it could plug in

The scorer needs only what an OSHA 300A already contains (hours worked, total recordables, DART cases), which a broker can collect at intake. It could run when an account is onboarded or renewed, pick the size-matched and state-matched peer set automatically, and write the loss narrative with the right confidence level: lean on the record when the evidence holds, and lead with controls, training, and other qualitative strengths when the account is too small for its record to prove much yet.

## Limits

- SOII rates are industry averages from a BLS sample survey, not carrier loss data. Workers' comp pricing runs on payroll, class codes, and experience mods, and this does not replace any of that.
- BLS research has linked part of the small-establishment gap to under-recording, so the 1-10 rate is the right peer set for "how does this firm look next to similar firms' logs", not proof that small shops are safer.
- Several Fernstone verticals have no exact SOII row and use a parent code (noted in `tsb/verticals.py`). Many size-class and New York cells are unpublished. The scorer falls back and says which peer set it used.
- The Poisson model treats injuries as independent events at a constant rate. Clustered events (one incident hurting several workers) make real uncertainty larger, not smaller.
- The size-class definitions (1-10, 11-49, 50-249, 250-999) were checked against the BLS 2023 size table (1.0, 2.1, 3.1, 2.8 for private industry), which the tests reproduce.

## Data and license

All data is from the U.S. Bureau of Labor Statistics SOII via the public API (https://api.bls.gov) and the code files at https://download.bls.gov/pub/time.series/is/. BLS data is a U.S. government work in the public domain. Code is MIT licensed (see `LICENSE`).

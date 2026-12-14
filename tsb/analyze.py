"""Cross-vertical table for every Fernstone vertical: levels, size gradient, noise, and
how many clean years a small account needs before 'no claims' is real evidence.

Writes out/vertical_table.csv and out/summary.json.
"""
import csv
import json
import statistics
from pathlib import Path

from tsb import bench
from tsb.client import clean_years_needed
from tsb.verticals import VERTICALS

OUT = Path(__file__).resolve().parent.parent / "out"
WINDOW = range(2021, 2026)


def row(key):
    ss, ind, label, fern = VERTICALS[key]
    r25 = bench.rate(key, 2025)
    mean_all, n_all = bench.pooled(key, WINDOW)
    mean_s1, n_s1 = bench.pooled(key, WINDOW, size=1)
    mean_s2, n_s2 = bench.pooled(key, WINDOW, size=2)
    # size-class ratio only over years where both are published, so mix of years doesn't bias it
    paired = [(bench.rate(key, y, size=1), bench.rate(key, y)) for y in WINDOW]
    paired = [(a, b) for a, b in paired if a is not None and b is not None]
    s1_ratio = round(sum(a for a, _ in paired) / sum(b for _, b in paired), 2) if paired else None
    series = [bench.rate(key, y) for y in WINDOW]
    series = [v for v in series if v is not None]
    swings = [abs(b - a) / a for a, b in zip(series, series[1:]) if a]
    ci = bench.rate_ci(key, 2025)
    ny, n_ny = bench.pooled(key, WINDOW, area="NY")
    return {
        "key": key, "soii_code": ind, "industry": label, "fernstone_vertical": fern,
        "trir_2025": r25, "dart_2025": bench.rate(key, 2025, case="dart"),
        "trir_2021_25_mean": round(mean_all, 2) if mean_all else None, "years_published": n_all,
        "rse_2025_pct": bench.rse(key, 2025),
        "ci95_2025": f"{ci[0]:.1f}-{ci[1]:.1f}" if ci else None,
        "trir_1_10_mean": round(mean_s1, 2) if mean_s1 else None, "years_1_10": n_s1,
        "ratio_1_10_to_all": s1_ratio, "paired_years_1_10": len(paired),
        "trir_11_49_mean": round(mean_s2, 2) if mean_s2 else None,
        "max_yoy_swing_pct": round(100 * max(swings), 0) if swings else None,
        "ny_trir_mean": round(ny, 2) if n_ny >= 3 else None,
        "clean_years_5_emp": round(clean_years_needed(mean_all, 5), 1) if mean_all else None,
        "clean_years_10_emp": round(clean_years_needed(mean_all, 10), 1) if mean_all else None,
        "clean_years_25_emp": round(clean_years_needed(mean_all, 25), 1) if mean_all else None,
        "clean_years_8_emp_size_matched": round(clean_years_needed(mean_s1, 8), 1) if mean_s1 else None,
    }


def main():
    OUT.mkdir(exist_ok=True)
    rows = [row(k) for k in VERTICALS]
    with open(OUT / "vertical_table.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    verts = [r for r in rows if r["fernstone_vertical"] != "Reference"]
    ratios = [r["ratio_1_10_to_all"] for r in verts if r["ratio_1_10_to_all"]]
    summary = {
        "verticals": len(verts),
        "with_size_1_10_published": len(ratios),
        "median_ratio_1_10_to_all": statistics.median(ratios) if ratios else None,
        "verticals_ratio_below_0_75": sum(1 for x in ratios if x < 0.75),
        "median_clean_years_10_emp": statistics.median(r["clean_years_10_emp"] for r in verts if r["clean_years_10_emp"]),
        "median_max_yoy_swing_pct": statistics.median(r["max_yoy_swing_pct"] for r in verts if r["max_yoy_swing_pct"] is not None),
        "ny_vs_us": {k: (r["ny_trir_mean"], r["trir_2021_25_mean"]) for k in ("all_private", "construction", "specialty_trades")
                     for r in rows if r["key"] == k},
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    return rows, summary


if __name__ == "__main__":
    rows, summary = main()
    cols = ["key", "trir_2025", "trir_2021_25_mean", "rse_2025_pct", "trir_1_10_mean", "ratio_1_10_to_all",
            "paired_years_1_10", "max_yoy_swing_pct", "ny_trir_mean", "clean_years_10_emp", "clean_years_8_emp_size_matched"]
    print("\t".join(cols))
    for r in rows:
        print("\t".join(str(r[c]) for c in cols))
    print(json.dumps(summary, indent=1))

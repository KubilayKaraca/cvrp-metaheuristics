# Origin: own code (Zehra Gebeş)
"""
Non-parametric statistical comparison between Tabu Search and Memetic GA (Task 7 Bonus).

Methodology:
    1. Pooled Wilcoxon signed-rank test across all (instance, seed) pairs
       (50 pairs in the full experiment) using scale-free relative percentage
       differences: 100 * (TS - GA) / GA. Raw cost differences and pooled raw
       medians are intentionally omitted because instance scales differ by an
       order of magnitude (Set A ~ 1,000 vs. MediDrone ~ 17,000).
       Note: sharing the same integer RNG seed does not induce true physical
       pairing between TS and GA; this pairing assumption must be stated
       explicitly in the report.
    2. Per-instance Mann–Whitney U tests (10 TS vs. 10 Memetic GA runs per
       instance), which require no pairing assumption between seeds. When both
       algorithms produce identical values on every run (e.g. 784 on A-n32-k5),
       p is reported as 1.0 ("Tie (identical)") instead of NaN.

Output:
    results/stat_tests.csv (or quick_stat_tests.csv for quick input).
"""

import argparse
from collections import defaultdict
import csv
import math
from pathlib import Path
import statistics
import sys

from scipy.stats import mannwhitneyu, wilcoxon

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.experiment_io import MAIN_INSTANCES, RESULTS_DIR

FIELDS = [
    "scope",
    "test",
    "metric",
    "n_ts",
    "n_ga",
    "median_ts",
    "median_ga",
    "median_rel_diff_pct",
    "statistic",
    "p_value",
    "significant_0_05",
    "better_median",
]


def safe_wilcoxon(diffs):
    if all(abs(d) <= 1e-12 for d in diffs):
        return 0.0, 1.0
    res = wilcoxon(diffs, alternative="two-sided")
    p_val = 1.0 if math.isnan(res.pvalue) else float(res.pvalue)
    return float(res.statistic), p_val


def safe_mannwhitney(ts_vals, ga_vals):
    all_vals = ts_vals + ga_vals
    if max(all_vals) - min(all_vals) <= 1e-12:
        u_mid = (len(ts_vals) * len(ga_vals)) / 2.0
        return u_mid, 1.0, True
    res = mannwhitneyu(ts_vals, ga_vals, alternative="two-sided")
    p_val = 1.0 if math.isnan(res.pvalue) else float(res.pvalue)
    return float(res.statistic), p_val, False


def main():
    parser = argparse.ArgumentParser(description="Run Wilcoxon and Mann–Whitney U tests.")
    parser.add_argument("--input", type=Path, default=RESULTS_DIR / "experiments.csv")
    args = parser.parse_args()

    is_quick = args.input.name.startswith("quick_")
    prefix = "quick_" if is_quick else ""
    out_csv = RESULTS_DIR / f"{prefix}stat_tests.csv"

    data = defaultdict(lambda: defaultdict(dict))
    with open(args.input, "r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            alg = row["algorithm"]
            if alg not in ("TabuSearch", "MemeticGA"):
                continue
            if row["feasible"].strip().lower() != "true" or row["cost"] == "":
                continue
            data[row["instance"]][alg][int(row["seed"])] = float(row["cost"])

    rows = []

    rel_diffs = []
    for inst in MAIN_INSTANCES:
        ts_map = data[inst].get("TabuSearch", {})
        ga_map = data[inst].get("MemeticGA", {})
        common_seeds = sorted(set(ts_map.keys()) & set(ga_map.keys()))
        for s in common_seeds:
            ts_c = ts_map[s]
            ga_c = ga_map[s]
            rel_diffs.append(100.0 * (ts_c - ga_c) / ga_c)

    if len(rel_diffs) >= 2:
        stat_rel, p_rel = safe_wilcoxon(rel_diffs)
        med_rel = statistics.median(rel_diffs)
        if all(abs(d) <= 1e-12 for d in rel_diffs):
            better_rel = "Tie (identical)"
        elif med_rel < -1e-12:
            better_rel = "TabuSearch"
        elif med_rel > 1e-12:
            better_rel = "MemeticGA"
        else:
            better_rel = "Tie"

        rows.append(
            {
                "scope": "ALL_POOLED",
                "test": "Wilcoxon_signed_rank",
                "metric": "rel_diff_pct_TS_vs_GA",
                "n_ts": len(rel_diffs),
                "n_ga": len(rel_diffs),
                "median_ts": "",
                "median_ga": "",
                "median_rel_diff_pct": f"{med_rel:+.4f}",
                "statistic": f"{stat_rel:.4f}",
                "p_value": f"{p_rel:.6g}",
                "significant_0_05": p_rel < 0.05,
                "better_median": better_rel,
            }
        )

    for inst in MAIN_INSTANCES:
        ts_vals = list(data[inst].get("TabuSearch", {}).values())
        ga_vals = list(data[inst].get("MemeticGA", {}).values())
        if not ts_vals or not ga_vals:
            continue
        stat_u, p_u, identical = safe_mannwhitney(ts_vals, ga_vals)
        med_ts = statistics.median(ts_vals)
        med_ga = statistics.median(ga_vals)
        if identical:
            better = "Tie (identical)"
        elif med_ts < med_ga - 1e-12:
            better = "TabuSearch"
        elif med_ga < med_ts - 1e-12:
            better = "MemeticGA"
        else:
            better = "Tie"

        rows.append(
            {
                "scope": inst,
                "test": "Mann_Whitney_U",
                "metric": "cost",
                "n_ts": len(ts_vals),
                "n_ga": len(ga_vals),
                "median_ts": f"{med_ts:.2f}",
                "median_ga": f"{med_ga:.2f}",
                "median_rel_diff_pct": f"{100.0 * (med_ts - med_ga) / med_ga:+.4f}",
                "statistic": f"{stat_u:.4f}",
                "p_value": f"{p_u:.6g}",
                "significant_0_05": p_u < 0.05,
                "better_median": better,
            }
        )

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print("\n=== Statistical Tests: TabuSearch vs. MemeticGA ===")
    for r in rows:
        if r["scope"] == "ALL_POOLED":
            med_info = f"med_rel_diff={r['median_rel_diff_pct']}%"
        else:
            med_info = f"med(TS)={r['median_ts']}, med(GA)={r['median_ga']}"
        print(
            f"{r['scope']:<17} | {r['test']:<20} | {med_info:<34} | "
            f"p={r['p_value']:<10} | sig={str(r['significant_0_05']):<5} | {r['better_median']}"
        )
    print(f"\nSaved statistical test results to {out_csv}")


if __name__ == "__main__":
    main()
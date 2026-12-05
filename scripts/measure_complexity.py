# Origin: own code (Elif Ozan)
"""
Empirical complexity validation and delta-evaluation benchmark (Task 6).

Methodology:
    - Generates synthetic instances in memory for n in [25, 50, 100, 200]
      (optionally 400 via --include-400) with Q = 100, demands in [1, 30],
      and coordinates in [0, 1000]. Because demand distribution and Q are
      fixed, average route length L stays roughly constant while K grows
      linearly with n.
    - Per-iteration timing removes fixed initialization overhead (such as
      Clarke–Wright and initial population creation) via the difference method:
          t_iter = (T(2M) - T(M)) / M
      taking the median over 3 independent repeats.
    - Delta vs. full re-evaluation: evaluates all valid relocate candidates on
      the Clarke–Wright solution once via O(1) relocate_delta and once via
      copy + apply_relocate + O(n) total_cost, measuring speedup ratio ~ O(n).

Theoretical vs. expected log–log slopes:
    - Tabu Search per iteration: O(n^2)                    -> expected slope ~ 2
    - Pure GA per generation:    O(P * K * n * L) ~ O(n^2) -> expected slope ~ 2
    - Memetic GA per generation: O(P * (K*n*L + R*n^2))    -> expected slope ~ 2
    - Delta speedup ratio:       O(n^3) / O(n^2) = O(n)    -> expected slope ~ 1
"""

import argparse
import csv
import os
from pathlib import Path
import platform
import statistics
import sys
import time

import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.clarke_wright import clarke_wright_savings
from src.cvrplib import build_distance_matrix
from src.evaluation import total_cost
from src.genetic_algorithm import genetic_algorithm
from src.instance_gen import generate_instance
from src.neighborhoods import apply_relocate, relocate_delta
from src.tabu_search import tabu_search

RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = PROJECT_ROOT / "figures"

REPEATS = 3
POP_SIZE = 30

M_TS = {25: 40, 50: 20, 100: 8, 200: 3, 400: 1}
M_PURE_GA = {25: 20, 50: 10, 100: 5, 200: 2, 400: 1}
M_MEMETIC_GA = {25: 8, 50: 4, 100: 2, 200: 1, 400: 1}


def print_hardware_info():
    print("=== Hardware & Environment ===")
    print(f"OS       : {platform.platform()}")
    print(f"Machine  : {platform.machine()}")
    print(f"Processor: {platform.processor() or 'N/A'}")
    print(f"CPU count: {os.cpu_count()}")
    print(f"Python   : {platform.python_version()}")
    print("==============================\n")


def measure_difference_method(run_fn, m_steps, repeats=REPEATS):
    """Measure (T(2M) - T(M)) / M across repeats and return median."""
    samples = []
    for rep in range(repeats):
        seed = 100 + rep

        t0 = time.perf_counter()
        run_fn(m_steps, seed)
        t_m = time.perf_counter() - t0

        t0 = time.perf_counter()
        run_fn(2 * m_steps, seed)
        t_2m = time.perf_counter() - t0

        per_iter = (t_2m - t_m) / m_steps
        samples.append(max(per_iter, 1e-9))
    return statistics.median(samples)


def enumerate_relocate_candidates(routes):
    """Collect all valid intra-route and inter-route relocate tuples (r1, p1, r2, p2)."""
    candidates = []
    num_routes = len(routes)
    for r1 in range(num_routes):
        len1 = len(routes[r1])
        for p1 in range(len1):
            if len1 >= 3:
                for p2 in range(len1):
                    if p2 != p1:
                        candidates.append((r1, p1, r1, p2))
            for r2 in range(num_routes):
                if r2 == r1:
                    continue
                for p2 in range(len(routes[r2]) + 1):
                    candidates.append((r1, p1, r2, p2))
    return candidates


def measure_delta_vs_full(inst, dist, repeats=REPEATS):
    """Compare full relocate neighborhood pass: O(1) delta vs. copy + total_cost."""
    routes = clarke_wright_savings(inst, dist)
    loads = [sum(inst.demands[c] for c in r) for r in routes]
    demands = inst.demands
    candidates = enumerate_relocate_candidates(routes)

    delta_times = []
    full_times = []

    for _ in range(repeats):
        t0 = time.perf_counter()
        acc = 0.0
        for r1, p1, r2, p2 in candidates:
            dc, _, _ = relocate_delta(routes, loads, r1, p1, r2, p2, dist, demands)
            acc += dc
        delta_times.append(time.perf_counter() - t0)

        t0 = time.perf_counter()
        acc_full = 0.0
        for r1, p1, r2, p2 in candidates:
            r_copy = [list(r) for r in routes]
            l_copy = list(loads)
            apply_relocate(r_copy, l_copy, r1, p1, r2, p2, demands)
            acc_full += total_cost(r_copy, dist)
        full_times.append(time.perf_counter() - t0)

        _ = acc + acc_full

    t_delta = statistics.median(delta_times)
    t_full = statistics.median(full_times)
    return t_delta, t_full, len(candidates)


def fit_loglog_slope(ns, ys):
    log_n = np.log10(np.asarray(ns, dtype=float))
    log_y = np.log10(np.asarray(ys, dtype=float))
    slope, intercept = np.polyfit(log_n, log_y, 1)
    return float(slope), float(intercept)


def make_loglog_figure(ns, series, delta_t, full_t, slopes):
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    n_arr = np.asarray(ns, dtype=float)
    n_grid = np.geomspace(n_arr[0], n_arr[-1], 100)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2))

    styles = {
        "TabuSearch": ("o", "#1f77b4", "Tabu Search (per iter)"),
        "PureGA": ("s", "#ff7f0e", "Pure GA (per gen, P=30)"),
        "MemeticGA": ("^", "#2ca02c", "Memetic GA (per gen, P=30)"),
    }
    for key, (marker, color, label) in styles.items():
        y_vals = np.asarray(series[key], dtype=float)
        slope, intercept = slopes[key]
        ax1.loglog(n_arr, y_vals, marker=marker, linestyle="none", color=color, markersize=7)
        ax1.loglog(
            n_grid,
            10 ** (intercept + slope * np.log10(n_grid)),
            linestyle="-",
            color=color,
            linewidth=1.8,
            label=f"{label} (slope = {slope:.2f})",
        )

    anchor_idx = 1 if len(n_arr) > 1 else 0
    ref_y2 = series["TabuSearch"][anchor_idx] * 0.45
    ref_y3 = series["MemeticGA"][anchor_idx] * 2.2
    ax1.loglog(
        n_grid,
        ref_y2 * (n_grid / n_arr[anchor_idx]) ** 2,
        linestyle="--",
        color="gray",
        alpha=0.8,
        label=r"Reference $O(n^2)$",
    )
    ax1.loglog(
        n_grid,
        ref_y3 * (n_grid / n_arr[anchor_idx]) ** 3,
        linestyle=":",
        color="black",
        alpha=0.75,
        label=r"Reference $O(n^3)$",
    )

    ax1.set_title("Per-Iteration / Per-Generation Time vs. n")
    ax1.set_xlabel("Number of customers (n)")
    ax1.set_ylabel("Median time per iteration / generation (s)")
    ax1.grid(True, which="both", linestyle="--", alpha=0.35)
    ax1.legend(fontsize=8.5, loc="upper left")

    s_d, b_d = slopes["RelocateDeltaPass"]
    s_f, b_f = slopes["RelocateFullPass"]
    s_ratio, _ = slopes["DeltaSpeedupRatio"]

    ax2.loglog(n_arr, delta_t, "o", color="#1f77b4", markersize=7)
    ax2.loglog(
        n_grid,
        10 ** (b_d + s_d * np.log10(n_grid)),
        "-",
        color="#1f77b4",
        linewidth=1.8,
        label=f"O(1) Delta pass (slope = {s_d:.2f})",
    )
    ax2.loglog(n_arr, full_t, "D", color="#d62728", markersize=7)
    ax2.loglog(
        n_grid,
        10 ** (b_f + s_f * np.log10(n_grid)),
        "-",
        color="#d62728",
        linewidth=1.8,
        label=f"Full copy + total_cost (slope = {s_f:.2f})",
    )

    ax2.loglog(
        n_grid,
        delta_t[anchor_idx] * 0.55 * (n_grid / n_arr[anchor_idx]) ** 2,
        linestyle="--",
        color="gray",
        alpha=0.8,
        label=r"Reference $O(n^2)$",
    )
    ax2.loglog(
        n_grid,
        full_t[anchor_idx] * 1.5 * (n_grid / n_arr[anchor_idx]) ** 3,
        linestyle=":",
        color="black",
        alpha=0.75,
        label=r"Reference $O(n^3)$",
    )

    ax2.set_title(f"Relocate Neighborhood: Delta vs. Full (Ratio slope = {s_ratio:.2f})")
    ax2.set_xlabel("Number of customers (n)")
    ax2.set_ylabel("Median time per full neighborhood scan (s)")
    ax2.grid(True, which="both", linestyle="--", alpha=0.35)
    ax2.legend(fontsize=8.5, loc="upper left")

    for ax in (ax1, ax2):
        ax.set_xticks(ns)
        ax.set_xticklabels([str(n) for n in ns])
        ax.xaxis.set_minor_locator(NullLocator())

    fig.tight_layout()
    png_path = FIGURES_DIR / "complexity_loglog.png"
    pdf_path = FIGURES_DIR / "complexity_loglog.pdf"
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)
    print(f"\nSaved plots to {png_path} and {pdf_path}")


def main():
    parser = argparse.ArgumentParser(description="Empirical complexity analysis (Task 6).")
    parser.add_argument(
        "--include-400",
        action="store_true",
        help="Also benchmark n = 400 (slower).",
    )
    args = parser.parse_args()

    print_hardware_info()

    ns = [25, 50, 100, 200] + ([400] if args.include_400 else [])
    series = {"TabuSearch": [], "PureGA": [], "MemeticGA": []}
    delta_times = []
    full_times = []
    ratios = []
    csv_rows = []

    for n in ns:
        inst = generate_instance(
            n=n,
            seed=19409 + n,
            Q=100,
            coord_max=1000,
            demand_range=(1, 30),
            name=f"scale_n{n}",
        )
        dist = build_distance_matrix(inst.coords, edge_weight_type="EUC_2D")
        print(f"Measuring n={n} (K={inst.K}, Q={inst.Q})...")

        t_ts = measure_difference_method(
            lambda m, s: tabu_search(
                inst, dist, seed=s, time_limit=None, max_iterations=m
            ),
            M_TS[n],
        )
        series["TabuSearch"].append(t_ts)
        csv_rows.append(
            {"n": n, "algorithm": "TabuSearch", "time_per_iter_s": t_ts, "repeats": REPEATS}
        )

        t_pure = measure_difference_method(
            lambda m, s: genetic_algorithm(
                inst,
                dist,
                seed=s,
                time_limit=None,
                max_generations=m,
                pop_size=POP_SIZE,
                memetic=False,
            ),
            M_PURE_GA[n],
        )
        series["PureGA"].append(t_pure)
        csv_rows.append(
            {"n": n, "algorithm": "PureGA", "time_per_iter_s": t_pure, "repeats": REPEATS}
        )

        t_mem = measure_difference_method(
            lambda m, s: genetic_algorithm(
                inst,
                dist,
                seed=s,
                time_limit=None,
                max_generations=m,
                pop_size=POP_SIZE,
                memetic=True,
            ),
            M_MEMETIC_GA[n],
        )
        series["MemeticGA"].append(t_mem)
        csv_rows.append(
            {"n": n, "algorithm": "MemeticGA", "time_per_iter_s": t_mem, "repeats": REPEATS}
        )

        t_d, t_f, num_cand = measure_delta_vs_full(inst, dist)
        ratio = t_f / t_d
        delta_times.append(t_d)
        full_times.append(t_f)
        ratios.append(ratio)
        csv_rows.append(
            {"n": n, "algorithm": "RelocateDeltaPass", "time_per_iter_s": t_d, "repeats": REPEATS}
        )
        csv_rows.append(
            {"n": n, "algorithm": "RelocateFullPass", "time_per_iter_s": t_f, "repeats": REPEATS}
        )
        csv_rows.append(
            {"n": n, "algorithm": "DeltaSpeedupRatio", "time_per_iter_s": ratio, "repeats": REPEATS}
        )

        print(
            f"  TS={t_ts*1000:7.2f} ms/iter | PureGA={t_pure*1000:7.2f} ms/gen | "
            f"MemeticGA={t_mem*1000:8.2f} ms/gen | "
            f"Relocate({num_cand} moves): delta={t_d*1000:6.2f} ms, "
            f"full={t_f*1000:8.2f} ms, speedup={ratio:5.1f}x"
        )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = RESULTS_DIR / "complexity.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["n", "algorithm", "time_per_iter_s", "repeats"]
        )
        writer.writeheader()
        writer.writerows(csv_rows)

    slopes = {
        "TabuSearch": fit_loglog_slope(ns, series["TabuSearch"]),
        "PureGA": fit_loglog_slope(ns, series["PureGA"]),
        "MemeticGA": fit_loglog_slope(ns, series["MemeticGA"]),
        "RelocateDeltaPass": fit_loglog_slope(ns, delta_times),
        "RelocateFullPass": fit_loglog_slope(ns, full_times),
        "DeltaSpeedupRatio": fit_loglog_slope(ns, ratios),
    }

    print("\n=== Fitted Log–Log Slopes (Empirical Scaling Exponents) ===")
    print(f"Tabu Search (per iter)   : {slopes['TabuSearch'][0]:.3f}  (theory ~ 2.0)")
    print(f"Pure GA (per gen)        : {slopes['PureGA'][0]:.3f}  (theory ~ 2.0)")
    print(f"Memetic GA (per gen)     : {slopes['MemeticGA'][0]:.3f}  (theory ~ 2.0)")
    print(f"Relocate Delta pass      : {slopes['RelocateDeltaPass'][0]:.3f}  (theory ~ 2.0)")
    print(f"Relocate Full pass       : {slopes['RelocateFullPass'][0]:.3f}  (theory ~ 3.0)")
    print(f"Delta speedup ratio      : {slopes['DeltaSpeedupRatio'][0]:.3f}  (theory ~ 1.0)")
    print(f"\nSaved measurements to {csv_path}")

    make_loglog_figure(ns, series, delta_times, full_times, slopes)


if __name__ == "__main__":
    main()
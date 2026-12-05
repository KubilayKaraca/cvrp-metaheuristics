# Origin: own code (Tuana Pektaş)
"""
Convergence curve plotter (best feasible cost vs. log time) for Task 7.

Plots:
    - Thin translucent step curves (where="post") for every individual seed,
      extended horizontally to the end of the wall-clock time budget.
    - Thick median curves over a 200-point log-spaced time grid; at each grid
      point t, only seeds that have already found a feasible solution by time t
      contribute to the median.
    - Horizontal dashed BKS reference line (when available).

Outputs:
    figures/convergence_<instance>.png and .pdf (prefixed with quick_ when
    reading quick_convergence.csv).
"""

import argparse
from bisect import bisect_right
from collections import defaultdict
import csv
from pathlib import Path
import statistics
import sys

import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.experiment_io import FIGURES_DIR, RESULTS_DIR, load_bks, load_instance

ALG_STYLES = {
    "TabuSearch": ("#1f77b4", "Tabu Search"),
    "MemeticGA": ("#d62728", "Memetic GA"),
}


def infer_budget(exp_csv, instance_name):
    """Read time_budget_s for instance from experiments.csv, or fall back to rule."""
    if exp_csv.exists():
        with open(exp_csv, "r", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["instance"] == instance_name and row["algorithm"] in ALG_STYLES:
                    return float(row["time_budget_s"])
    inst, _ = load_instance(instance_name)
    return 30.0 if inst.n <= 50 else 60.0


def main():
    parser = argparse.ArgumentParser(description="Plot convergence curves for an instance.")
    parser.add_argument("--instance", type=str, default="A-n45-k6")
    parser.add_argument("--input", type=Path, default=RESULTS_DIR / "convergence.csv")
    parser.add_argument("--experiments", type=Path, default=None)
    args = parser.parse_args()

    is_quick = args.input.name.startswith("quick_")
    prefix = "quick_" if is_quick else ""
    exp_csv = args.experiments or (RESULTS_DIR / f"{prefix}experiments.csv")

    budget = infer_budget(exp_csv, args.instance)
    bks = load_bks(args.instance)

    traces = defaultdict(lambda: defaultdict(list))
    with open(args.input, "r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["instance"] != args.instance:
                continue
            alg = row["algorithm"]
            if alg not in ALG_STYLES:
                continue
            seed = int(row["seed"])
            t_s = max(float(row["time_s"]), 1e-4)
            c_val = float(row["best_cost"])
            traces[alg][seed].append((t_s, c_val))

    for alg in traces:
        for seed in traces[alg]:
            traces[alg][seed].sort(key=lambda p: p[0])

    all_times = [
        t for alg_map in traces.values() for pts in alg_map.values() for t, _ in pts
    ]
    if not all_times:
        raise ValueError(f"No convergence points found for {args.instance} in {args.input}.")

    t_min = max(min(all_times), 1e-3)
    t_max = max(budget, max(all_times))
    t_grid = np.geomspace(t_min, t_max, 200)

    fig, ax = plt.subplots(figsize=(8.5, 5.2))

    for alg, (color, label) in ALG_STYLES.items():
        seed_map = traces.get(alg, {})
        if not seed_map:
            continue

        for seed, pts in sorted(seed_map.items()):
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            if xs[-1] < t_max:
                xs.append(t_max)
                ys.append(ys[-1])
            ax.step(xs, ys, where="post", color=color, alpha=0.22, linewidth=1.0)

        med_x = []
        med_y = []
        prepared = {
            seed: ([p[0] for p in pts], [p[1] for p in pts])
            for seed, pts in seed_map.items()
        }
        for t in t_grid:
            vals = []
            for ts_list, cs_list in prepared.values():
                idx = bisect_right(ts_list, t) - 1
                if idx >= 0:
                    vals.append(cs_list[idx])
            if vals:
                med_x.append(t)
                med_y.append(statistics.median(vals))

        if med_x:
            ax.plot(
                med_x,
                med_y,
                color=color,
                linewidth=2.4,
                label=f"{label} (median, {len(seed_map)} seeds)",
            )

    if bks is not None:
        ax.axhline(
            bks,
            color="black",
            linestyle="--",
            linewidth=1.5,
            label=f"BKS = {bks:.0f}",
        )

    ax.set_xscale("log")
    ax.set_xlim(t_min * 0.9, t_max * 1.05)
    ax.set_xlabel("Elapsed wall-clock time (s, log scale)")
    ax.set_ylabel("Best feasible cost")
    ax.set_title(
        f"Convergence Curves on {args.instance} (budget = {budget:.0f}s)",
        pad=32,
    )
    ax.grid(True, which="both", linestyle="--", alpha=0.35)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
        ncol=3,
        frameon=True,
        fontsize=9,
    )

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    png_path = FIGURES_DIR / f"{prefix}convergence_{args.instance}.png"
    pdf_path = FIGURES_DIR / f"{prefix}convergence_{args.instance}.pdf"
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved convergence plots to {png_path} and {pdf_path}")


if __name__ == "__main__":
    main()
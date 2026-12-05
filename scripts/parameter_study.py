# Origin: own code (Elif Ozan)
"""
Parameter sensitivity study (Task 7).

Primary study (--study tenure, default):
    - Instance: A-n45-k6, equal budget = 30s per run, seeds 1..5.
    - Tabu Search tenure ranges: (3, 5), (7, 12), (15, 20), (25, 30).
    - Outputs: results/param_tenure.csv, figures/param_tenure.png and .pdf.

Optional secondary study (--study mutation or --study all):
    - Instance: A-n45-k6, equal budget = 30s per run, seeds 1..5.
    - Memetic GA mutation rates (pm): 0.05, 0.20, 0.50.
    - Outputs: results/param_mutation.csv, figures/param_mutation.png and .pdf.

Both studies flush after every run and resume automatically if interrupted.
"""

import argparse
from collections import defaultdict
import csv
from pathlib import Path
import statistics
import sys

import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.experiment_io import FIGURES_DIR, RESULTS_DIR, load_bks, load_instance
from src.feasibility import check_feasibility
from src.genetic_algorithm import genetic_algorithm
from src.tabu_search import tabu_search

INSTANCE_NAME = "A-n45-k6"
TENURE_RANGES = [(3, 5), (7, 12), (15, 20), (25, 30)]
MUTATION_RATES = [0.05, 0.20, 0.50]

FIELDS = [
    "instance",
    "parameter",
    "setting",
    "seed",
    "time_budget_s",
    "cost",
    "bks",
    "gap_pct",
    "feasible",
    "iterations",
    "runtime_s",
]


def load_done(csv_path):
    done = set()
    if not csv_path.exists() or csv_path.stat().st_size == 0:
        return done
    with open(csv_path, "r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            done.add((row["setting"], int(row["seed"])))
    return done


def plot_errorbar(csv_path, setting_order, x_label, title, out_stem):
    gaps_by_setting = defaultdict(list)
    with open(csv_path, "r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["feasible"].strip().lower() == "true" and row["gap_pct"] != "":
                gaps_by_setting[row["setting"]].append(float(row["gap_pct"]))

    xs = []
    labels = []
    means = []
    stds = []
    for idx, label in enumerate(setting_order):
        vals = gaps_by_setting.get(label, [])
        if not vals:
            continue
        xs.append(idx)
        labels.append(label)
        means.append(statistics.mean(vals))
        stds.append(statistics.stdev(vals) if len(vals) >= 2 else 0.0)

    if not xs:
        print(f"[WARNING] No feasible data found in {csv_path}; skipping plot.")
        return

    lower_err = [max(0.0, min(m, s)) for m, s in zip(means, stds)]
    upper_err = list(stds)

    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.errorbar(
        xs,
        means,
        yerr=[lower_err, upper_err],
        fmt="o-",
        capsize=6,
        linewidth=2.0,
        markersize=7,
        color="#1f77b4",
    )

    for x, m, s in zip(xs, means, stds):
        ax.annotate(
            f"{m:.2f}% ± {s:.2f}%",
            (x, m + s),
            textcoords="offset points",
            xytext=(0, 7),
            ha="center",
            va="bottom",
            fontsize=8.5,
        )

    top_val = max(m + s for m, s in zip(means, stds))
    y_max = max(top_val * 1.20, 0.5)
    ax.set_ylim(-0.1, y_max)
    ax.set_xlim(xs[0] - 0.45, xs[-1] + 0.45)

    ax.set_xticks(xs)
    ax.set_xticklabels(labels)
    ax.set_xlabel(x_label)
    ax.set_ylabel("Gap to BKS (%, mean ± std)")
    ax.set_title(title)
    ax.grid(True, linestyle="--", alpha=0.35)

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    png_path = FIGURES_DIR / f"{out_stem}.png"
    pdf_path = FIGURES_DIR / f"{out_stem}.pdf"
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved parameter plot to {png_path} and {pdf_path}")


def run_tenure_study(inst, dist, bks, seeds, budget, prefix):
    csv_path = RESULTS_DIR / f"{prefix}param_tenure.csv"
    done = load_done(csv_path)
    is_new = (not csv_path.exists()) or csv_path.stat().st_size == 0

    setting_order = [f"{lo}-{hi}" for lo, hi in TENURE_RANGES]
    total = len(TENURE_RANGES) * len(seeds)
    count = len(done)

    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
            f.flush()

        for lo, hi in TENURE_RANGES:
            label = f"{lo}-{hi}"
            for seed in seeds:
                if (label, seed) in done:
                    continue
                res = tabu_search(
                    inst,
                    dist,
                    seed=seed,
                    time_limit=budget,
                    tenure_min=lo,
                    tenure_max=hi,
                )
                feasible = False
                cost_val = None
                if res.routes is not None and res.cost is not None:
                    chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
                    feasible = chk.feasible
                    cost_val = float(chk.cost) if chk.cost is not None else float(res.cost)
                gap = 100.0 * (cost_val - bks) / bks if (feasible and cost_val is not None) else ""

                writer.writerow(
                    {
                        "instance": INSTANCE_NAME,
                        "parameter": "tabu_tenure",
                        "setting": label,
                        "seed": seed,
                        "time_budget_s": budget,
                        "cost": f"{cost_val:.6f}" if (feasible and cost_val is not None) else "",
                        "bks": f"{bks:.6f}",
                        "gap_pct": f"{gap:.4f}" if gap != "" else "",
                        "feasible": feasible,
                        "iterations": res.iterations,
                        "runtime_s": f"{res.elapsed_time:.6f}",
                    }
                )
                f.flush()
                count += 1
                gap_str = f"{gap:+.2f}%" if gap != "" else "INFEAS"
                print(f"[Tenure {count:2d}/{total}] {label:<5} | seed={seed} | gap={gap_str}")

    plot_errorbar(
        csv_path,
        setting_order,
        x_label="Tabu tenure range [min-max]",
        title=f"Tabu Search Tenure Sensitivity on {INSTANCE_NAME} ({len(seeds)} seeds, {budget:.0f}s)",
        out_stem=f"{prefix}param_tenure",
    )


def run_mutation_study(inst, dist, bks, seeds, budget, prefix):
    csv_path = RESULTS_DIR / f"{prefix}param_mutation.csv"
    done = load_done(csv_path)
    is_new = (not csv_path.exists()) or csv_path.stat().st_size == 0

    setting_order = [f"{pm:.2f}" for pm in MUTATION_RATES]
    total = len(MUTATION_RATES) * len(seeds)
    count = len(done)

    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
            f.flush()

        for pm in MUTATION_RATES:
            label = f"{pm:.2f}"
            for seed in seeds:
                if (label, seed) in done:
                    continue
                res = genetic_algorithm(
                    inst,
                    dist,
                    seed=seed,
                    time_limit=budget,
                    pm=pm,
                    memetic=True,
                )
                feasible = False
                cost_val = None
                if res.routes is not None and res.cost is not None:
                    chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
                    feasible = chk.feasible
                    cost_val = float(chk.cost) if chk.cost is not None else float(res.cost)
                gap = 100.0 * (cost_val - bks) / bks if (feasible and cost_val is not None) else ""

                writer.writerow(
                    {
                        "instance": INSTANCE_NAME,
                        "parameter": "mutation_rate",
                        "setting": label,
                        "seed": seed,
                        "time_budget_s": budget,
                        "cost": f"{cost_val:.6f}" if (feasible and cost_val is not None) else "",
                        "bks": f"{bks:.6f}",
                        "gap_pct": f"{gap:.4f}" if gap != "" else "",
                        "feasible": feasible,
                        "iterations": res.iterations,
                        "runtime_s": f"{res.elapsed_time:.6f}",
                    }
                )
                f.flush()
                count += 1
                gap_str = f"{gap:+.2f}%" if gap != "" else "INFEAS"
                print(f"[Mutation {count:2d}/{total}] pm={label} | seed={seed} | gap={gap_str}")

    plot_errorbar(
        csv_path,
        setting_order,
        x_label="Mutation rate (pm)",
        title=f"Memetic GA Mutation Sensitivity on {INSTANCE_NAME} ({len(seeds)} seeds, {budget:.0f}s)",
        out_stem=f"{prefix}param_mutation",
    )


def main():
    parser = argparse.ArgumentParser(description="Run parameter sensitivity study (Task 7).")
    parser.add_argument(
        "--study",
        choices=["tenure", "mutation", "all"],
        default="tenure",
        help="Which parameter study to run (default: tenure).",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Quick smoke test: 2 seeds, 2s budget, writes to quick_* files.",
    )
    args = parser.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    prefix = "quick_" if args.quick else ""
    seeds = [1, 2] if args.quick else [1, 2, 3, 4, 5]
    budget = 2.0 if args.quick else 30.0

    inst, dist = load_instance(INSTANCE_NAME)
    bks = load_bks(INSTANCE_NAME)

    if args.study in ("tenure", "all"):
        run_tenure_study(inst, dist, bks, seeds, budget, prefix)
    if args.study in ("mutation", "all"):
        run_mutation_study(inst, dist, bks, seeds, budget, prefix)


if __name__ == "__main__":
    main()
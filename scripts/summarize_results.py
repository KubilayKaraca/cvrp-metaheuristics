# Origin: own code (Tuana Pektaş)
"""
Aggregate raw experiment results into summary CSV, console table, and LaTeX rows.

Input CSV: results/experiments.csv (or custom via --input).
Outputs:
    - results/summary.csv (or quick_summary.csv for quick input):
      instance, n, K, bks, algorithm, feasible_runs, best_cost, mean_cost,
      std_cost, best_gap_pct, mean_gap_pct, mean_runtime_s, mean_iterations.
    - report/tables/results_table.tex: ready-to-include LaTeX tabular rows.

Notes:
    - Sample standard deviation uses statistics.stdev (dividing by n - 1) when
      at least 2 feasible runs exist; left blank otherwise.
    - MediDrone has no published BKS, so gap columns remain blank (— in LaTeX).
"""

import argparse
from collections import defaultdict
import csv
from pathlib import Path
import statistics
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.experiment_io import MAIN_INSTANCES, REPORT_TABLES_DIR, RESULTS_DIR

ALG_ORDER = ["Clarke-Wright", "TabuSearch", "MemeticGA"]
SUMMARY_FIELDS = [
    "instance",
    "n",
    "K",
    "bks",
    "algorithm",
    "feasible_runs",
    "best_cost",
    "mean_cost",
    "std_cost",
    "best_gap_pct",
    "mean_gap_pct",
    "mean_runtime_s",
    "mean_iterations",
]


def _fmt(val, decimals=2, fallback="—"):
    if val is None or val == "":
        return fallback
    return f"{float(val):.{decimals}f}"


def _tex_escape(text):
    return text.replace("_", r"\_")


def main():
    parser = argparse.ArgumentParser(description="Summarize CVRP experiment results.")
    parser.add_argument(
        "--input",
        type=Path,
        default=RESULTS_DIR / "experiments.csv",
        help="Path to raw experiments CSV.",
    )
    parser.add_argument("--output-csv", type=Path, default=None)
    parser.add_argument("--output-tex", type=Path, default=None)
    args = parser.parse_args()

    is_quick = args.input.name.startswith("quick_")
    prefix = "quick_" if is_quick else ""
    out_csv = args.output_csv or (RESULTS_DIR / f"{prefix}summary.csv")
    out_tex = args.output_tex or (REPORT_TABLES_DIR / f"{prefix}results_table.tex")

    grouped = defaultdict(list)
    seen_instances = []
    with open(args.input, "r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            inst = row["instance"]
            alg = row["algorithm"]
            if inst not in seen_instances:
                seen_instances.append(inst)
            grouped[(inst, alg)].append(row)

    ordered_instances = [i for i in MAIN_INSTANCES if i in seen_instances] + [
        i for i in seen_instances if i not in MAIN_INSTANCES
    ]

    summary_rows = []
    for inst in ordered_instances:
        for alg in ALG_ORDER:
            runs = grouped.get((inst, alg))
            if not runs:
                continue

            total_runs = len(runs)
            n_val = int(runs[0]["n"])
            k_val = int(runs[0]["K"])
            bks_str = runs[0]["bks"]
            bks_val = float(bks_str) if bks_str != "" else None

            feas_runs = [r for r in runs if r["feasible"].strip().lower() == "true" and r["cost"] != ""]
            feas_costs = [float(r["cost"]) for r in feas_runs]
            runtimes = [float(r["runtime_s"]) for r in runs]
            iters = [float(r["iterations"]) for r in runs]

            best_cost = min(feas_costs) if feas_costs else None
            mean_cost = statistics.mean(feas_costs) if feas_costs else None
            std_cost = statistics.stdev(feas_costs) if len(feas_costs) >= 2 else None

            best_gap = (
                100.0 * (best_cost - bks_val) / bks_val
                if (best_cost is not None and bks_val is not None)
                else None
            )
            mean_gap = (
                100.0 * (mean_cost - bks_val) / bks_val
                if (mean_cost is not None and bks_val is not None)
                else None
            )

            summary_rows.append(
                {
                    "instance": inst,
                    "n": n_val,
                    "K": k_val,
                    "bks": f"{bks_val:.2f}" if bks_val is not None else "",
                    "algorithm": alg,
                    "feasible_runs": f"{len(feas_runs)}/{total_runs}",
                    "best_cost": f"{best_cost:.2f}" if best_cost is not None else "",
                    "mean_cost": f"{mean_cost:.2f}" if mean_cost is not None else "",
                    "std_cost": f"{std_cost:.2f}" if std_cost is not None else "",
                    "best_gap_pct": f"{best_gap:.2f}" if best_gap is not None else "",
                    "mean_gap_pct": f"{mean_gap:.2f}" if mean_gap is not None else "",
                    "mean_runtime_s": f"{statistics.mean(runtimes):.2f}",
                    "mean_iterations": f"{statistics.mean(iters):.1f}",
                }
            )

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(summary_rows)

    header = (
        f"{'Instance':<17} | {'Algorithm':<13} | {'Feas':>5} | {'BKS':>7} | "
        f"{'Best':>8} | {'Mean':>8} | {'Std':>7} | {'BestGap':>7} | "
        f"{'MeanGap':>7} | {'Time(s)':>7} | {'Iters':>7}"
    )
    print("\n" + header)
    print("-" * len(header))
    for r in summary_rows:
        print(
            f"{r['instance']:<17} | {r['algorithm']:<13} | {r['feasible_runs']:>5} | "
            f"{_fmt(r['bks'], 1):>7} | {_fmt(r['best_cost'], 2):>8} | "
            f"{_fmt(r['mean_cost'], 2):>8} | {_fmt(r['std_cost'], 2):>7} | "
            f"{_fmt(r['best_gap_pct'], 2):>7} | {_fmt(r['mean_gap_pct'], 2):>7} | "
            f"{_fmt(r['mean_runtime_s'], 2):>7} | {_fmt(r['mean_iterations'], 1):>7}"
        )

    out_tex.parent.mkdir(parents=True, exist_ok=True)
    tex_lines = [
        "% Auto-generated by scripts/summarize_results.py",
        "% Columns: Instance & Algorithm & Feas. & BKS & Best & Mean & Std & Best Gap (%) & Mean Gap (%) & Time (s) & Iters",
    ]
    prev_inst = None
    for r in summary_rows:
        if prev_inst is not None and r["instance"] != prev_inst:
            tex_lines.append(r"\midrule")
        inst_cell = _tex_escape(r["instance"]) if r["instance"] != prev_inst else ""
        prev_inst = r["instance"]
        bks_cell = _fmt(r["bks"], 0, "--")
        tex_lines.append(
            f"{inst_cell} & {r['algorithm']} & {r['feasible_runs']} & {bks_cell} & "
            f"{_fmt(r['best_cost'], 2, '--')} & {_fmt(r['mean_cost'], 2, '--')} & "
            f"{_fmt(r['std_cost'], 2, '--')} & {_fmt(r['best_gap_pct'], 2, '--')} & "
            f"{_fmt(r['mean_gap_pct'], 2, '--')} & {_fmt(r['mean_runtime_s'], 2, '--')} & "
            f"{_fmt(r['mean_iterations'], 1, '--')} \\\\"
        )
    out_tex.write_text("\n".join(tex_lines) + "\n", encoding="utf-8")

    print(f"\nSaved summary CSV to {out_csv} and LaTeX rows to {out_tex}.")


if __name__ == "__main__":
    main()
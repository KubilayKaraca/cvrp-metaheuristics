# Origin: own code (Kubilay Karaca)
"""
Main comparative experiment runner for Task 7.

Experimental protocol:
    - Instances: A-n32-k5, A-n45-k6, A-n60-k9, A-n80-k10, medidrone_s19409.
    - Seeds: 1..10 for both Tabu Search and Memetic GA (memetic=True).
    - Equal wall-clock time budgets: 30s for n <= 50, 60s for n > 50.
      Both algorithms include initialization time inside the budget.
    - Clarke–Wright Savings is deterministic and runs once per instance (seed=0).
    - Loop order: instance -> seed -> (TabuSearch, MemeticGA) back-to-back so
      interrupted runs stay balanced across algorithms.
    - Resume support: skips any (instance, algorithm, seed) already present in
      the experiments CSV; flushes after every run.

Output CSV schemas:
    results/experiments.csv:
        instance      : Instance name.
        n             : Number of customers.
        K             : Fleet size limit.
        algorithm     : Clarke-Wright, TabuSearch, or MemeticGA.
        seed          : RNG seed (0 for deterministic Clarke-Wright, 1..10 otherwise).
        time_budget_s : Wall-clock budget in seconds (0 for Clarke-Wright).
        cost          : Recomputed solution cost (empty if infeasible / None).
        bks           : Reference BKS cost (empty for MediDrone).
        gap_pct       : 100 * (cost - bks) / bks (empty if infeasible or no BKS).
        routes        : Number of active (non-empty) routes (empty if None).
        feasible      : True if independent feasibility checker passes, else False.
        iterations    : TS iterations or GA generations (1 for Clarke-Wright).
        runtime_s     : Measured wall-clock runtime in seconds.

    results/convergence.csv:
        instance      : Instance name.
        algorithm     : TabuSearch or MemeticGA.
        seed          : RNG seed.
        time_s        : Elapsed wall-clock time of improvement (seconds).
        best_cost     : Best feasible cost achieved at time_s.

    results/best_routes.json:
        Nested mapping best[instance][algorithm] = {seed, cost, routes} for the
        best feasible solution observed across all seeds.
"""

import argparse
import csv
import json
import os
from pathlib import Path
import platform
import sys
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.clarke_wright import clarke_wright_savings
from src.evaluation import total_cost
from src.experiment_io import MAIN_INSTANCES, RESULTS_DIR, load_bks, load_instance
from src.feasibility import check_feasibility
from src.genetic_algorithm import genetic_algorithm
from src.tabu_search import tabu_search

EXP_FIELDS = [
    "instance",
    "n",
    "K",
    "algorithm",
    "seed",
    "time_budget_s",
    "cost",
    "bks",
    "gap_pct",
    "routes",
    "feasible",
    "iterations",
    "runtime_s",
]
CONV_FIELDS = ["instance", "algorithm", "seed", "time_s", "best_cost"]


def write_hardware_info(path):
    """Record OS, CPU, core count, and Python version for experimental reporting."""
    lines = [
        f"OS        : {platform.platform()}",
        f"Machine   : {platform.machine()}",
        f"Processor : {platform.processor() or 'N/A'}",
        f"CPU count : {os.cpu_count()}",
        f"Python    : {platform.python_version()}",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_completed_keys(exp_csv):
    """Read already completed (instance, algorithm, seed) triples for resume."""
    completed = set()
    if not exp_csv.exists() or exp_csv.stat().st_size == 0:
        return completed
    with open(exp_csv, "r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            completed.add((row["instance"], row["algorithm"], int(row["seed"])))
    return completed


def load_best_routes(json_path):
    if not json_path.exists():
        return {}
    return json.loads(json_path.read_text(encoding="utf-8"))


def save_best_routes(json_path, data):
    tmp_path = json_path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp_path.replace(json_path)


def maybe_update_best(best_data, json_path, instance_name, algorithm, seed, cost, routes):
    inst_entry = best_data.setdefault(instance_name, {})
    prev = inst_entry.get(algorithm)
    if prev is None or cost < prev["cost"]:
        inst_entry[algorithm] = {
            "seed": int(seed),
            "cost": float(cost),
            "routes": [[int(c) for c in r] for r in routes],
        }
        save_best_routes(json_path, best_data)


def format_remaining(seconds):
    if seconds < 60:
        return f"{seconds:.0f} s"
    return f"{seconds / 60.0:.1f} min"


def main():
    parser = argparse.ArgumentParser(description="Run CVRP comparative experiments (Task 7).")
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Quick smoke test: 2 seeds, 2s budget, writes to results/quick_* files.",
    )
    args = parser.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    prefix = "quick_" if args.quick else ""
    exp_csv = RESULTS_DIR / f"{prefix}experiments.csv"
    conv_csv = RESULTS_DIR / f"{prefix}convergence.csv"
    best_json = RESULTS_DIR / f"{prefix}best_routes.json"
    hw_txt = RESULTS_DIR / f"{prefix}hardware.txt"

    seeds = [1, 2] if args.quick else list(range(1, 11))
    write_hardware_info(hw_txt)

    completed = load_completed_keys(exp_csv)
    best_data = load_best_routes(best_json)

    loaded = {}
    budgets = {}
    bks_map = {}
    for name in MAIN_INSTANCES:
        inst, dist = load_instance(name)
        loaded[name] = (inst, dist)
        bks_map[name] = load_bks(name)
        if args.quick:
            budgets[name] = 2.0
        else:
            budgets[name] = 30.0 if inst.n <= 50 else 60.0

    total_stochastic = len(MAIN_INSTANCES) * len(seeds) * 2
    done_stochastic = sum(
        1
        for name in MAIN_INSTANCES
        for s in seeds
        for alg in ("TabuSearch", "MemeticGA")
        if (name, alg, s) in completed
    )
    remaining_budget_s = sum(
        budgets[name]
        for name in MAIN_INSTANCES
        for s in seeds
        for alg in ("TabuSearch", "MemeticGA")
        if (name, alg, s) not in completed
    )

    exp_is_new = (not exp_csv.exists()) or exp_csv.stat().st_size == 0
    conv_is_new = (not conv_csv.exists()) or conv_csv.stat().st_size == 0

    print(
        f"Mode: {'QUICK' if args.quick else 'FULL'} | "
        f"Stochastic progress: {done_stochastic}/{total_stochastic} | "
        f"Estimated remaining: ~{format_remaining(remaining_budget_s)}"
    )

    with (
        open(exp_csv, "a", newline="", encoding="utf-8") as f_exp,
        open(conv_csv, "a", newline="", encoding="utf-8") as f_conv,
    ):
        exp_writer = csv.DictWriter(f_exp, fieldnames=EXP_FIELDS)
        conv_writer = csv.DictWriter(f_conv, fieldnames=CONV_FIELDS)
        if exp_is_new:
            exp_writer.writeheader()
            f_exp.flush()
        if conv_is_new:
            conv_writer.writeheader()
            f_conv.flush()

        for name in MAIN_INSTANCES:
            inst, dist = loaded[name]
            bks = bks_map[name]
            budget = budgets[name]

            if (name, "Clarke-Wright", 0) not in completed:
                t0 = time.perf_counter()
                cw_routes = clarke_wright_savings(inst, dist)
                cw_runtime = time.perf_counter() - t0
                cw_cost = float(total_cost(cw_routes, dist))
                cw_chk = check_feasibility(inst, dist, cw_routes, reported_cost=cw_cost)
                cw_gap = (
                    100.0 * (cw_cost - bks) / bks
                    if (bks is not None and cw_chk.feasible)
                    else ""
                )
                exp_writer.writerow(
                    {
                        "instance": name,
                        "n": inst.n,
                        "K": inst.K,
                        "algorithm": "Clarke-Wright",
                        "seed": 0,
                        "time_budget_s": 0.0,
                        "cost": f"{cw_cost:.6f}",
                        "bks": f"{bks:.6f}" if bks is not None else "",
                        "gap_pct": f"{cw_gap:.4f}" if cw_gap != "" else "",
                        "routes": len(cw_routes),
                        "feasible": cw_chk.feasible,
                        "iterations": 1,
                        "runtime_s": f"{cw_runtime:.6f}",
                    }
                )
                f_exp.flush()
                completed.add((name, "Clarke-Wright", 0))
                if cw_chk.feasible:
                    maybe_update_best(
                        best_data, best_json, name, "Clarke-Wright", 0, cw_cost, cw_routes
                    )
                print(
                    f"[CW] {name:<16} | cost={cw_cost:9.2f} | "
                    f"routes={len(cw_routes)}/{inst.K} | feasible={cw_chk.feasible}"
                )

            for seed in seeds:
                for alg in ("TabuSearch", "MemeticGA"):
                    if (name, alg, seed) in completed:
                        continue

                    if alg == "TabuSearch":
                        res = tabu_search(inst, dist, seed=seed, time_limit=budget)
                    else:
                        res = genetic_algorithm(
                            inst, dist, seed=seed, time_limit=budget, memetic=True
                        )

                    feasible = False
                    cost_val = None
                    route_count = ""
                    if res.routes is not None and res.cost is not None:
                        chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
                        feasible = chk.feasible
                        cost_val = float(chk.cost) if chk.cost is not None else float(res.cost)
                        route_count = sum(1 for r in res.routes if len(r) > 0)

                    gap_val = (
                        100.0 * (cost_val - bks) / bks
                        if (feasible and cost_val is not None and bks is not None)
                        else ""
                    )

                    exp_writer.writerow(
                        {
                            "instance": name,
                            "n": inst.n,
                            "K": inst.K,
                            "algorithm": alg,
                            "seed": seed,
                            "time_budget_s": budget,
                            "cost": f"{cost_val:.6f}" if (feasible and cost_val is not None) else "",
                            "bks": f"{bks:.6f}" if bks is not None else "",
                            "gap_pct": f"{gap_val:.4f}" if gap_val != "" else "",
                            "routes": route_count,
                            "feasible": feasible,
                            "iterations": res.iterations,
                            "runtime_s": f"{res.elapsed_time:.6f}",
                        }
                    )
                    f_exp.flush()

                    for t_s, best_c in res.convergence:
                        conv_writer.writerow(
                            {
                                "instance": name,
                                "algorithm": alg,
                                "seed": seed,
                                "time_s": f"{t_s:.6f}",
                                "best_cost": f"{best_c:.6f}",
                            }
                        )
                    f_conv.flush()

                    if feasible and cost_val is not None:
                        maybe_update_best(
                            best_data, best_json, name, alg, seed, cost_val, res.routes
                        )

                    completed.add((name, alg, seed))
                    done_stochastic += 1
                    remaining_budget_s = max(0.0, remaining_budget_s - budget)

                    cost_str = f"{cost_val:9.2f}" if (feasible and cost_val is not None) else "   INFEAS"
                    gap_str = f"{gap_val:+6.2f}%" if gap_val != "" else "    N/A"
                    print(
                        f"[{done_stochastic:3d}/{total_stochastic}] "
                        f"{name:<16} | {alg:<10} | seed={seed:2d} | "
                        f"cost={cost_str} | gap={gap_str} | iters={res.iterations:5d} | "
                        f"rem ~{format_remaining(remaining_budget_s)}"
                    )

    print(f"\nDone. Results written to {exp_csv}, {conv_csv}, and {best_json}.")


if __name__ == "__main__":
    main()
# Origin: own code (Tuana Pektaş)
"""
Tiny-instance ground-truth experiment (Task 2c & Task 7).

Evaluates Clarke–Wright (deterministic, 1 run), Tabu Search (10 seeds), and
Memetic GA (memetic=True, 10 seeds) under equal wall-clock time budgets on
tiny_n7 through tiny_n12 (n = 7, 8, 9, 10, 11, 12), recording exact optimum
hit rates in results/tiny_results.csv.
"""

import csv
import math
from pathlib import Path
import sys
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.clarke_wright import clarke_wright_savings
from src.cvrplib import build_distance_matrix, parse_sol, parse_vrp
from src.evaluation import total_cost
from src.feasibility import check_feasibility
from src.genetic_algorithm import genetic_algorithm
from src.tabu_search import tabu_search

INSTANCES_DIR = PROJECT_ROOT / "instances"
RESULTS_DIR = PROJECT_ROOT / "results"
TINY_NAMES = ["tiny_n7", "tiny_n8", "tiny_n9", "tiny_n10", "tiny_n11", "tiny_n12"]
SEEDS = list(range(1, 11))
TIME_BUDGET_S = 1.5


def is_exact_opt(cost, optimum):
    return cost is not None and math.isclose(cost, optimum, rel_tol=0.0, abs_tol=1e-6)

def fmt_cost(value):
    return "N/A" if value is None else f"{value:.0f}"


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = RESULTS_DIR / "tiny_results.csv"

    rows = []
    summary = {}

    for name in TINY_NAMES:
        inst = parse_vrp(INSTANCES_DIR / f"{name}.vrp")
        dist = build_distance_matrix(
            inst.coords,
            edge_weight_type=inst.edge_weight_type,
            strait_x=inst.strait_x,
            crossing_penalty=inst.crossing_penalty,
        )
        _, optimum = parse_sol(INSTANCES_DIR / f"{name}.sol")

        t0 = time.perf_counter()
        cw_routes = clarke_wright_savings(inst, dist)
        cw_time = time.perf_counter() - t0
        cw_cost = float(total_cost(cw_routes, dist))
        cw_chk = check_feasibility(inst, dist, cw_routes, reported_cost=cw_cost)
        cw_hit = cw_chk.feasible and is_exact_opt(cw_cost, optimum)

        rows.append(
            {
                "instance": name,
                "algorithm": "Clarke-Wright",
                "seed": 0,
                "cost": cw_cost,
                "optimum": optimum,
                "gap_pct": 100.0 * (cw_cost - optimum) / optimum,
                "reached_optimum": cw_hit,
                "feasible": cw_chk.feasible,
                "runtime_s": round(cw_time, 6),
            }
        )

        ts_hits = 0
        ts_costs = []
        for seed in SEEDS:
            res = tabu_search(inst, dist, seed=seed, time_limit=TIME_BUDGET_S)
            feasible = False
            if res.routes is not None and res.cost is not None:
                chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
                assert chk.feasible, f"TS {name} seed={seed} infeasible: {chk.errors}"
                feasible = chk.feasible
            hit = feasible and is_exact_opt(res.cost, optimum)
            if hit:
                ts_hits += 1
            if res.cost is not None:
                ts_costs.append(res.cost)

            rows.append(
                {
                    "instance": name,
                    "algorithm": "TabuSearch",
                    "seed": seed,
                    "cost": res.cost if res.cost is not None else "",
                    "optimum": optimum,
                    "gap_pct": (
                        100.0 * (res.cost - optimum) / optimum
                        if res.cost is not None
                        else ""
                    ),
                    "reached_optimum": hit,
                    "feasible": feasible,
                    "runtime_s": round(res.elapsed_time, 6),
                }
            )

        ga_hits = 0
        ga_costs = []
        for seed in SEEDS:
            res = genetic_algorithm(
                inst,
                dist,
                seed=seed,
                time_limit=TIME_BUDGET_S,
                memetic=True,
            )
            feasible = False
            if res.routes is not None and res.cost is not None:
                chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
                assert chk.feasible, f"GA {name} seed={seed} infeasible: {chk.errors}"
                feasible = chk.feasible
            hit = feasible and is_exact_opt(res.cost, optimum)
            if hit:
                ga_hits += 1
            if res.cost is not None:
                ga_costs.append(res.cost)

            rows.append(
                {
                    "instance": name,
                    "algorithm": "MemeticGA",
                    "seed": seed,
                    "cost": res.cost if res.cost is not None else "",
                    "optimum": optimum,
                    "gap_pct": (
                        100.0 * (res.cost - optimum) / optimum
                        if res.cost is not None
                        else ""
                    ),
                    "reached_optimum": hit,
                    "feasible": feasible,
                    "runtime_s": round(res.elapsed_time, 6),
                }
            )

        summary[name] = (
            optimum,
            cw_cost,
            cw_hit,
            ts_hits,
            min(ts_costs) if ts_costs else None,
            ga_hits,
            min(ga_costs) if ga_costs else None,
        )

    fieldnames = [
        "instance",
        "algorithm",
        "seed",
        "cost",
        "optimum",
        "gap_pct",
        "reached_optimum",
        "feasible",
        "runtime_s",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n=== Tiny Instance Results (equal time budget = {TIME_BUDGET_S:.1f}s, seeds 1..10) ===")
    for name in TINY_NAMES:
        opt, cw_c, cw_hit, ts_h, ts_best, ga_h, ga_best = summary[name]
        cw_flag = "OPT (already optimal)" if cw_hit else f"+{100.0 * (cw_c - opt) / opt:.2f}%"
        print(
            f"{name}: opt={opt:.0f} | CW={cw_c:.0f} ({cw_flag}) | "
            f"TS {ts_h}/{len(SEEDS)} (best={fmt_cost(ts_best)}) | "
            f"Memetic-GA {ga_h}/{len(SEEDS)} (best={fmt_cost(ga_best)})"
        )
    print(f"\nSaved raw results to {csv_path}")


if __name__ == "__main__":
    main()
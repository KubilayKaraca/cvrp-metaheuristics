# Origin: own code (Kubilay Karaca)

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
from src.tabu_search import tabu_search

INSTANCES_DIR = PROJECT_ROOT / "instances"


def main():
    name = "A-n32-k5"
    inst = parse_vrp(INSTANCES_DIR / f"{name}.vrp")
    dist = build_distance_matrix(
        inst.coords,
        edge_weight_type=inst.edge_weight_type,
        strait_x=inst.strait_x,
        crossing_penalty=inst.crossing_penalty,
    )
    _, bks = parse_sol(INSTANCES_DIR / f"{name}.sol")

    t0 = time.perf_counter()
    cw_routes = clarke_wright_savings(inst, dist)
    cw_time = time.perf_counter() - t0
    cw_cost = float(total_cost(cw_routes, dist))
    cw_chk = check_feasibility(inst, dist, cw_routes, reported_cost=cw_cost)
    cw_gap = 100.0 * (cw_cost - bks) / bks

    ts_res = tabu_search(inst, dist, seed=42, time_limit=10.0)

    print(f"\n=== Milestone 2 Demo: {name} (n={inst.n}, Q={inst.Q}, K={inst.K}, BKS={bks:.0f}) ===")
    print(f"{'Algorithm':<18} | {'Cost':>8} | {'Gap (%)':>8} | {'Routes':>7} | {'Feasible':>8} | {'Time (s)':>8}")
    print("-" * 72)
    print(
        f"{'Clarke-Wright':<18} | {cw_cost:8.2f} | {cw_gap:7.2f}% | "
        f"{len(cw_routes):>3d}/{inst.K:<3d} | {str(cw_chk.feasible):>8} | {cw_time:8.4f}"
    )

    if ts_res.routes is None or ts_res.cost is None:
        print(
            f"{'Tabu Search':<18} | {'N/A':>8} | {'N/A':>8} | "
            f"{'N/A':>7} | {'False':>8} | {ts_res.elapsed_time:8.2f}"
        )
        print(
            f"\nWARNING: Tabu Search found no feasible solution within the limit "
            f"({ts_res.iterations} iterations)."
        )
    else:
        ts_chk = check_feasibility(inst, dist, ts_res.routes, reported_cost=ts_res.cost)
        ts_gap = 100.0 * (ts_res.cost - bks) / bks
        print(
            f"{'Tabu Search':<18} | {ts_res.cost:8.2f} | {ts_gap:7.2f}% | "
            f"{len(ts_res.routes):>3d}/{inst.K:<3d} | {str(ts_chk.feasible):>8} | {ts_res.elapsed_time:8.2f}"
        )
        print(
            f"\nTabu Search iterations: {ts_res.iterations} | "
            f"Improvements logged: {len(ts_res.convergence)}"
        )


if __name__ == "__main__":
    main()
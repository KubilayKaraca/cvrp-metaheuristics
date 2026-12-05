# Origin: own code (Zehra Gebeş)
"""Tests for the exact CVRP solver and generation of ground-truth .sol files."""

from itertools import combinations, permutations
import math
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.clarke_wright import clarke_wright_savings
from src.cvrplib import VRPInstance, build_distance_matrix, parse_sol, parse_vrp
from src.evaluation import total_cost
from src.exact import solve_exact
from src.feasibility import check_feasibility
from src.genetic_algorithm import genetic_algorithm
from src.instance_gen import write_sol
from src.tabu_search import tabu_search

INSTANCES_DIR = PROJECT_ROOT / "instances"
TINY_NAMES = ["tiny_n7", "tiny_n8", "tiny_n9", "tiny_n10", "tiny_n11", "tiny_n12"]


def load_with_dist(name):
    inst = parse_vrp(INSTANCES_DIR / f"{name}.vrp")
    dist = build_distance_matrix(
        inst.coords,
        edge_weight_type=inst.edge_weight_type,
        strait_x=inst.strait_x,
        crossing_penalty=inst.crossing_penalty,
    )
    return inst, dist


def brute_force_cvrp(instance, dist):
    """
    Completely independent brute-force CVRP solver:
    enumerates all customer permutations and all valid route cut positions
    producing at most K capacity-feasible routes.
    """
    n = instance.n
    Q = instance.Q
    K = min(instance.K, n)
    demands = instance.demands

    cut_patterns = []
    for num_cuts in range(K):
        for cuts in combinations(range(1, n), num_cuts):
            cut_patterns.append((0,) + cuts + (n,))

    best_cost = math.inf
    for perm in permutations(range(1, n + 1)):
        for bounds in cut_patterns:
            total = 0.0
            feasible = True
            for idx in range(len(bounds) - 1):
                start = bounds[idx]
                end = bounds[idx + 1]
                load = 0
                prev = 0
                for pos in range(start, end):
                    c = perm[pos]
                    load += demands[c]
                    if load > Q:
                        feasible = False
                        break
                    total += dist[prev][c]
                    prev = c
                if not feasible:
                    break
                total += dist[prev][0]
                if total >= best_cost:
                    feasible = False
                    break
            if feasible and total < best_cost:
                best_cost = total

    return best_cost


def test_handcrafted_4_customer():
    coords = [(0.0, 0.0), (10.0, 0.0), (20.0, 0.0), (0.0, 10.0), (0.0, 20.0)]
    demands = [0, 1, 1, 1, 1]
    dist = build_distance_matrix(coords, edge_weight_type="EUC_2D")

    inst_q2 = VRPInstance("hand_q2", 4, 2, 2, coords, demands, "EUC_2D")
    res_q2 = solve_exact(inst_q2, dist)
    chk_q2 = check_feasibility(inst_q2, dist, res_q2.routes, reported_cost=res_q2.cost)
    assert chk_q2.feasible, chk_q2.errors
    assert math.isclose(res_q2.cost, 80.0, abs_tol=1e-6), res_q2

    inst_q4 = VRPInstance("hand_q4", 4, 4, 1, coords, demands, "EUC_2D")
    res_q4 = solve_exact(inst_q4, dist)
    chk_q4 = check_feasibility(inst_q4, dist, res_q4.routes, reported_cost=res_q4.cost)
    assert chk_q4.feasible, chk_q4.errors
    assert math.isclose(res_q4.cost, 68.0, abs_tol=1e-6), res_q4
    assert res_q4.routes in ([[1, 2, 4, 3]], [[3, 4, 2, 1]]), res_q4.routes

    print(
        f"[PASS] Handcrafted 4-customer: Q=2 -> {res_q2.cost:.0f} ({res_q2.routes}), "
        f"Q=4 -> {res_q4.cost:.0f} ({res_q4.routes})"
    )


def test_guard_n_gt_12():
    dummy = VRPInstance(
        "too_big",
        13,
        100,
        5,
        [(0.0, 0.0)] * 14,
        [0] + [1] * 13,
        "EUC_2D",
    )
    try:
        solve_exact(dummy, [[0] * 14 for _ in range(14)])
        raise AssertionError("Expected ValueError for n > 12")
    except ValueError:
        print("[PASS] Guard check: n > 12 raises ValueError")


def test_bruteforce_tiny_n7():
    inst, dist = load_with_dist("tiny_n7")
    exact_res = solve_exact(inst, dist)
    bf_cost = brute_force_cvrp(inst, dist)
    assert math.isclose(exact_res.cost, bf_cost, abs_tol=1e-6), (
        f"DP ({exact_res.cost}) != brute force ({bf_cost})"
    )
    print(
        f"[PASS] Independent brute-force check on tiny_n7: "
        f"DP={exact_res.cost:.0f} == brute_force={bf_cost:.0f}"
    )


def test_tiny_instances_and_write_sols():
    for name in TINY_NAMES:
        inst, dist = load_with_dist(name)
        exact_res = solve_exact(inst, dist)

        chk = check_feasibility(inst, dist, exact_res.routes, reported_cost=exact_res.cost)
        assert chk.feasible, f"{name} exact solution infeasible: {chk.errors}"
        assert math.isclose(exact_res.cost, total_cost(exact_res.routes, dist), abs_tol=1e-6)

        cw_routes = clarke_wright_savings(inst, dist)
        cw_cost = float(total_cost(cw_routes, dist))
        ts_res = tabu_search(inst, dist, seed=1, time_limit=1.0)
        ga_res = genetic_algorithm(inst, dist, seed=1, time_limit=1.0, memetic=True)

        assert exact_res.cost <= cw_cost + 1e-6, f"{name}: exact > CW"
        assert ts_res.cost is not None and exact_res.cost <= ts_res.cost + 1e-6, (
            f"{name}: exact > TS"
        )
        assert ga_res.cost is not None and exact_res.cost <= ga_res.cost + 1e-6, (
            f"{name}: exact > GA"
        )

        sol_path = INSTANCES_DIR / f"{name}.sol"
        write_sol(exact_res.routes, exact_res.cost, sol_path)
        parsed_routes, parsed_cost = parse_sol(sol_path)
        assert parsed_routes == exact_res.routes
        assert math.isclose(parsed_cost, exact_res.cost, abs_tol=1e-6)

        print(
            f"[PASS] {name}: exact={exact_res.cost:.0f} (routes={len(exact_res.routes)}/{inst.K}) "
            f"| CW={cw_cost:.0f} | TS={ts_res.cost:.0f} | GA={ga_res.cost:.0f} "
            f"-> saved {sol_path.name}"
        )


if __name__ == "__main__":
    test_handcrafted_4_customer()
    test_guard_n_gt_12()
    test_bruteforce_tiny_n7()
    test_tiny_instances_and_write_sols()
    print("\nAll exact solver tests passed successfully.")
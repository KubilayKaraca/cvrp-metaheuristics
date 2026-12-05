# Origin: own code (Tuana Pektaş) — tests for Split DP decoders.

import math
from pathlib import Path
import random
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.cvrplib import VRPInstance, build_distance_matrix, parse_sol, parse_vrp
from src.evaluation import total_cost
from src.feasibility import check_feasibility
from src.split import routes_to_giant_tour, split, split_basic

INSTANCES_DIR = PROJECT_ROOT / "instances"
BENCHMARKS = {
    "A-n32-k5": 784,
    "A-n45-k6": 944,
    "A-n60-k9": 1354,
    "A-n80-k10": 1763,
}


def load_with_dist(name):
    inst = parse_vrp(INSTANCES_DIR / f"{name}.vrp")
    dist = build_distance_matrix(
        inst.coords,
        edge_weight_type=inst.edge_weight_type,
        strait_x=inst.strait_x,
        crossing_penalty=inst.crossing_penalty,
    )
    return inst, dist


def test_stage1_routes_to_giant_tour():
    routes, _ = parse_sol(INSTANCES_DIR / "A-n32-k5.sol")
    tour = routes_to_giant_tour(routes)
    assert len(tour) == 31 and sorted(tour) == list(range(1, 32)), (
        f"A-n32-k5 giant tour invalid: len={len(tour)}"
    )
    print("[PASS] Stage 1: routes_to_giant_tour on A-n32-k5 (31 unique customers)")


def test_stage2_split_basic_tiny():
    coords = [(0.0, 0.0), (10.0, 0.0), (20.0, 0.0), (0.0, 10.0), (0.0, 20.0)]
    demands = [0, 1, 1, 1, 1]

    inst_q2 = VRPInstance("tiny_q2", 4, 2, 2, coords, demands, "EUC_2D")
    dist = build_distance_matrix(coords, edge_weight_type="EUC_2D")
    res_q2 = split_basic([1, 2, 3, 4], inst_q2, dist)
    assert math.isclose(res_q2.distance, 80.0, abs_tol=1e-6), res_q2
    assert check_feasibility(inst_q2, dist, res_q2.routes, reported_cost=res_q2.distance).feasible

    inst_q4 = VRPInstance("tiny_q4", 4, 4, 1, coords, demands, "EUC_2D")
    res_q4 = split_basic([1, 2, 4, 3], inst_q4, dist)
    assert math.isclose(res_q4.distance, 68.0, abs_tol=1e-6), res_q4
    assert check_feasibility(inst_q4, dist, res_q4.routes, reported_cost=res_q4.distance).feasible
    print("[PASS] Stage 2: split_basic on 4-customer tiny instances (Q=2 -> 80, Q=4 -> 68)")


def test_stage2_and_3_bks_tours():
    for name, expected_bks in BENCHMARKS.items():
        inst, dist = load_with_dist(name)
        sol_routes, bks = parse_sol(INSTANCES_DIR / f"{name}.sol")
        assert math.isclose(bks, expected_bks, abs_tol=1e-6)
        tour = routes_to_giant_tour(sol_routes)

        basic_res = split_basic(tour, inst, dist)
        assert math.isclose(basic_res.distance, bks, abs_tol=1e-6), (
            f"{name} split_basic={basic_res.distance} != BKS={bks}"
        )

        pen_res = split(tour, inst, dist)
        assert pen_res.overload == 0, f"{name} unexpected overload={pen_res.overload}"
        assert len(pen_res.routes) <= inst.K, f"{name} routes={len(pen_res.routes)} > K={inst.K}"
        assert math.isclose(pen_res.distance, bks, abs_tol=1e-6), (
            f"{name} split={pen_res.distance} != BKS={bks}"
        )
        assert math.isclose(pen_res.distance, total_cost(pen_res.routes, dist), abs_tol=1e-6)
        chk = check_feasibility(inst, dist, pen_res.routes, reported_cost=pen_res.distance)
        assert chk.feasible, f"{name} checker failed: {chk.errors}"

        print(
            f"[PASS] {name}: split_basic={basic_res.distance:.0f}, "
            f"split={pen_res.distance:.0f}, routes={len(pen_res.routes)}/{inst.K}, ov=0"
        )


def test_stage3_random_tours():
    rng = random.Random(42)
    for name in ["A-n32-k5", "A-n45-k6", "medidrone_s19409"]:
        inst, dist = load_with_dist(name)
        base = list(range(1, inst.n + 1))
        feasible_count = 0

        for _ in range(100):
            tour = list(base)
            rng.shuffle(tour)
            res = split(tour, inst, dist)

            assert len(res.routes) <= inst.K, f"{name} exceeded K: {len(res.routes)} > {inst.K}"
            exact_dist = total_cost(res.routes, dist)
            assert math.isclose(res.distance, exact_dist, rel_tol=1e-9, abs_tol=1e-6), (
                f"{name} distance mismatch: {res.distance} != {exact_dist}"
            )
            if res.overload == 0:
                feasible_count += 1
                chk = check_feasibility(inst, dist, res.routes, reported_cost=res.distance)
                assert chk.feasible, f"{name} 0-overload failed checker: {chk.errors}"

        print(
            f"[PASS] Stage 3 random tours on {name}: 100 tours <= K={inst.K}, "
            f"feasible_random={feasible_count}/100"
        )


if __name__ == "__main__":
    test_stage1_routes_to_giant_tour()
    test_stage2_split_basic_tiny()
    test_stage2_and_3_bks_tours()
    test_stage3_random_tours()
    print("\nAll Split tests passed successfully.")
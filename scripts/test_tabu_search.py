# Origin: own code (Zehra Gebeş)

import math
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.cvrplib import VRPInstance, build_distance_matrix, parse_sol, parse_vrp
from src.feasibility import check_feasibility
from src.tabu_search import tabu_search

INSTANCES_DIR = PROJECT_ROOT / "instances"


def load_with_dist(name):
    inst = parse_vrp(INSTANCES_DIR / f"{name}.vrp")
    dist = build_distance_matrix(
        inst.coords,
        edge_weight_type=inst.edge_weight_type,
        strait_x=inst.strait_x,
        crossing_penalty=inst.crossing_penalty,
    )
    return inst, dist


def test_tiny_q2():
    coords = [(0.0, 0.0), (10.0, 0.0), (20.0, 0.0), (0.0, 10.0), (0.0, 20.0)]
    demands = [0, 1, 1, 1, 1]
    inst = VRPInstance(
        name="tiny_ts_Q2",
        n=4,
        Q=2,
        K=2,
        coords=coords,
        demands=demands,
        edge_weight_type="EUC_2D",
    )
    dist = build_distance_matrix(inst.coords, edge_weight_type="EUC_2D")
    res = tabu_search(inst, dist, seed=1, time_limit=None, max_iterations=100)
    assert res.routes is not None
    chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
    assert chk.feasible, f"Tiny Q=2 infeasible: {chk.errors}"
    assert math.isclose(res.cost, 80.0, abs_tol=1e-6), f"Expected 80, got {res.cost}"
    print(f"[PASS] Tiny Q=2: cost={res.cost:.2f}, routes={res.routes}")


def test_a_n32_k5():
    inst, dist = load_with_dist("A-n32-k5")
    _, bks = parse_sol(INSTANCES_DIR / "A-n32-k5.sol")
    res = tabu_search(inst, dist, seed=42, time_limit=10.0)
    assert res.routes is not None
    chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
    assert chk.feasible, f"A-n32-k5 infeasible: {chk.errors}"
    gap = 100.0 * (res.cost - bks) / bks
    assert gap < 7.40, f"A-n32-k5 gap {gap:.2f}% is not < 7.40%"
    print(
        f"[PASS] A-n32-k5: cost={res.cost:.2f}, BKS={bks:.2f}, "
        f"gap={gap:.2f}%, routes={len(res.routes)}/{inst.K}, iters={res.iterations}"
    )


def test_a_n45_k6():
    inst, dist = load_with_dist("A-n45-k6")
    _, bks = parse_sol(INSTANCES_DIR / "A-n45-k6.sol")
    res = tabu_search(inst, dist, seed=42, time_limit=10.0)
    assert res.routes is not None
    chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
    assert chk.feasible, f"A-n45-k6 infeasible: {chk.errors}"
    assert len(res.routes) <= 6, f"A-n45-k6 routes={len(res.routes)} > 6"
    gap = 100.0 * (res.cost - bks) / bks
    print(
        f"[PASS] A-n45-k6: cost={res.cost:.2f}, BKS={bks:.2f}, "
        f"gap={gap:.2f}%, routes={len(res.routes)}/{inst.K}, iters={res.iterations}"
    )


def test_reproducibility():
    inst, dist = load_with_dist("A-n32-k5")
    res1 = tabu_search(inst, dist, seed=123, time_limit=None, max_iterations=150)
    res2 = tabu_search(inst, dist, seed=123, time_limit=None, max_iterations=150)
    assert res1.routes == res2.routes, "Routes differ across identical seeded runs"
    assert res1.cost == res2.cost, "Costs differ across identical seeded runs"
    assert res1.iterations == res2.iterations
    print(f"[PASS] Reproducibility: identical cost={res1.cost:.2f} over {res1.iterations} iters")


def test_medidrone():
    inst, dist = load_with_dist("medidrone_s19409")
    res = tabu_search(inst, dist, seed=42, time_limit=10.0)
    assert res.routes is not None
    chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
    assert chk.feasible, f"MediDrone infeasible: {chk.errors}"
    print(
        f"[PASS] medidrone_s19409: cost={res.cost:.2f}, "
        f"routes={len(res.routes)}/{inst.K}, iters={res.iterations}"
    )


if __name__ == "__main__":
    test_tiny_q2()
    test_a_n32_k5()
    test_a_n45_k6()
    test_reproducibility()
    test_medidrone()
    print("\nTüm Tabu Search testleri başarıyla geçti.")
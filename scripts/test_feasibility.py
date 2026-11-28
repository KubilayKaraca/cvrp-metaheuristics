# Origin: own code (Kubilay Karaca)

import math
from pathlib import Path
import sys
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.cvrplib import build_distance_matrix, parse_sol, parse_vrp
from src.feasibility import check_feasibility

INSTANCES_DIR = PROJECT_ROOT / "instances"
BENCHMARKS = ["A-n32-k5", "A-n45-k6", "A-n60-k9", "A-n80-k10"]


def has_tag(errors, tag):
    prefix = f"{tag}:"
    return any(err.startswith(prefix) for err in errors)


def copy_routes(routes):
    return [list(r) for r in routes]


def test_positive_benchmarks():
    for name in BENCHMARKS:
        inst = parse_vrp(INSTANCES_DIR / f"{name}.vrp")
        dist = build_distance_matrix(
            inst.coords,
            edge_weight_type=inst.edge_weight_type,
            strait_x=inst.strait_x,
            crossing_penalty=inst.crossing_penalty,
        )
        routes, sol_cost = parse_sol(INSTANCES_DIR / f"{name}.sol")

        res = check_feasibility(inst, dist, routes, reported_cost=sol_cost)
        assert res.feasible, f"{name} uygun olmalıydı, hatalar: {res.errors}"
        assert res.errors == [], f"{name} hata listesi boş olmalıydı: {res.errors}"
        assert res.cost is not None and math.isclose(
            res.cost, sol_cost, rel_tol=1e-9, abs_tol=1e-6
        ), f"{name} maliyet uyuşmadı: {res.cost} != {sol_cost}"
        print(f"[PASS] Olumlu test: {name} (cost={res.cost}, loads={res.loads})")


def test_negative_and_edge_cases():
    inst = parse_vrp(INSTANCES_DIR / "A-n32-k5.vrp")
    dist = build_distance_matrix(
        inst.coords,
        edge_weight_type=inst.edge_weight_type,
        strait_x=inst.strait_x,
        crossing_penalty=inst.crossing_penalty,
    )
    base_routes, base_cost = parse_sol(INSTANCES_DIR / "A-n32-k5.sol")

    r = copy_routes(base_routes)
    r[1].append(r[0][0])
    res = check_feasibility(inst, dist, r)
    assert not res.feasible and has_tag(res.errors, "DUPLICATE"), res.errors
    print("[PASS] Olumsuz test: DUPLICATE")

    r = copy_routes(base_routes)
    r[0].pop()
    res = check_feasibility(inst, dist, r)
    assert not res.feasible and has_tag(res.errors, "MISSING"), res.errors
    print("[PASS] Olumsuz test: MISSING")

    r = copy_routes(base_routes)
    r.sort(key=lambda route: sum(inst.demands[c] for c in route), reverse=True)
    merged = [r[0] + r[1]] + r[2:]
    res = check_feasibility(inst, dist, merged)
    assert not res.feasible and has_tag(res.errors, "OVERLOAD"), res.errors
    print("[PASS] Olumsuz test: OVERLOAD")

    r = copy_routes(base_routes)
    split_idx = next(i for i, route in enumerate(r) if len(route) >= 2)
    target = r.pop(split_idx)
    r.append(target[:1])
    r.append(target[1:])
    res = check_feasibility(inst, dist, r)
    assert not res.feasible and has_tag(res.errors, "TOO_MANY_ROUTES"), res.errors
    print("[PASS] Olumsuz test: TOO_MANY_ROUTES")

    r = copy_routes(base_routes)
    r[0].insert(0, 0)
    res = check_feasibility(inst, dist, r)
    assert not res.feasible and has_tag(res.errors, "DEPOT_IN_ROUTE"), res.errors
    print("[PASS] Olumsuz test: DEPOT_IN_ROUTE")

    r = copy_routes(base_routes)
    r[0].append(999)
    res = check_feasibility(inst, dist, r)
    assert not res.feasible and has_tag(res.errors, "INVALID_ID"), res.errors
    assert res.cost is None, f"Geçersiz ID varken cost None olmalı, gelen: {res.cost}"
    print("[PASS] Olumsuz test: INVALID_ID")

    r = copy_routes(base_routes)
    res = check_feasibility(inst, dist, r, reported_cost=base_cost + 1)
    assert not res.feasible and has_tag(res.errors, "COST_MISMATCH"), res.errors
    print("[PASS] Olumsuz test: COST_MISMATCH")

    r = copy_routes(base_routes)
    r.append([])
    res = check_feasibility(inst, dist, r, reported_cost=base_cost)
    assert res.feasible and res.errors == [], f"Boş rota hata vermemeliydi: {res.errors}"
    assert res.cost is not None and math.isclose(
        res.cost, base_cost, rel_tol=1e-9, abs_tol=1e-6
    )
    print("[PASS] Sınır testi: Boş rota [] uygun")

    np_routes = [np.array(route, dtype=np.int64) for route in base_routes]
    res = check_feasibility(inst, dist, np_routes, reported_cost=base_cost)
    assert res.feasible and res.errors == [], f"NumPy rotaları uygun olmalıydı: {res.errors}"
    assert res.cost is not None and math.isclose(
        res.cost, base_cost, rel_tol=1e-9, abs_tol=1e-6
    )
    print("[PASS] Sınır testi: NumPy (np.int64) rotaları uygun")

    r = copy_routes(base_routes)
    r[0][0] = True
    res = check_feasibility(inst, dist, r)
    assert not res.feasible and has_tag(res.errors, "INVALID_ID"), res.errors
    assert res.cost is None
    print("[PASS] Olumsuz test: bool (True) -> INVALID_ID")


if __name__ == "__main__":
    test_positive_benchmarks()
    test_negative_and_edge_cases()
    print("Tüm feasibility checker testleri başarıyla geçti.")
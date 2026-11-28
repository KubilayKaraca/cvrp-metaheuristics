# Origin: own code (Kubilay Karaca)

import math
from pathlib import Path
import sys
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.clarke_wright import clarke_wright_savings
from src.cvrplib import VRPInstance, build_distance_matrix, parse_sol, parse_vrp
from src.evaluation import total_cost
from src.feasibility import check_feasibility

INSTANCES_DIR = PROJECT_ROOT / "instances"
BENCHMARKS = ["A-n32-k5", "A-n45-k6", "A-n60-k9", "A-n80-k10"]


def test_handcrafted_small_instances():
    coords = [(0.0, 0.0), (10.0, 0.0), (20.0, 0.0), (0.0, 10.0), (0.0, 20.0)]
    demands = [0, 1, 1, 1, 1]

    inst_q2 = VRPInstance(
        name="tiny_cw_Q2",
        n=4,
        Q=2,
        K=2,
        coords=coords,
        demands=demands,
        edge_weight_type="EUC_2D",
    )
    dist_q2 = build_distance_matrix(inst_q2.coords, edge_weight_type="EUC_2D")
    routes_q2 = clarke_wright_savings(inst_q2, dist_q2)
    cost_q2 = total_cost(routes_q2, dist_q2)
    res_q2 = check_feasibility(inst_q2, dist_q2, routes_q2, reported_cost=cost_q2)

    assert routes_q2 == [[1, 2], [3, 4]], f"Q=2 beklenen [[1, 2], [3, 4]], gelen: {routes_q2}"
    assert cost_q2 == 80, f"Q=2 beklenen maliyet 80, gelen: {cost_q2}"
    assert res_q2.feasible, f"Q=2 checker hatası: {res_q2.errors}"
    print(f"[PASS] Küçük test Q=2: routes={routes_q2}, cost={cost_q2}")

    inst_q4 = VRPInstance(
        name="tiny_cw_Q4",
        n=4,
        Q=4,
        K=1,
        coords=coords,
        demands=demands,
        edge_weight_type="EUC_2D",
    )
    dist_q4 = build_distance_matrix(inst_q4.coords, edge_weight_type="EUC_2D")
    routes_q4 = clarke_wright_savings(inst_q4, dist_q4)
    cost_q4 = total_cost(routes_q4, dist_q4)
    res_q4 = check_feasibility(inst_q4, dist_q4, routes_q4, reported_cost=cost_q4)

    assert routes_q4 == [[1, 2, 4, 3]], f"Q=4 beklenen [[1, 2, 4, 3]], gelen: {routes_q4}"
    assert cost_q4 == 68, f"Q=4 beklenen maliyet 68, gelen: {cost_q4}"
    assert res_q4.feasible, f"Q=4 checker hatası: {res_q4.errors}"
    print(f"[PASS] Küçük test Q=4: routes={routes_q4}, cost={cost_q4}")


def run_instance_check(name, has_sol=True):
    inst = parse_vrp(INSTANCES_DIR / f"{name}.vrp")
    dist = build_distance_matrix(
        inst.coords,
        edge_weight_type=inst.edge_weight_type,
        strait_x=inst.strait_x,
        crossing_penalty=inst.crossing_penalty,
    )

    t0 = time.perf_counter()
    routes = clarke_wright_savings(inst, dist)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    cost = total_cost(routes, dist)
    res = check_feasibility(inst, dist, routes, reported_cost=cost)

    other_errors = [err for err in res.errors if not err.startswith("TOO_MANY_ROUTES:")]
    assert other_errors == [], f"{name}: beklenmeyen checker hataları: {other_errors}"
    assert res.cost is not None and math.isclose(res.cost, cost, rel_tol=1e-9, abs_tol=1e-6)

    if has_sol:
        _, bks = parse_sol(INSTANCES_DIR / f"{name}.sol")
        gap = 100.0 * (cost - bks) / bks
        bks_str = f"{bks:.2f}"
        gap_str = f"{gap:+.2f}%"
    else:
        bks_str = "N/A"
        gap_str = "N/A"

    k_note = ""
    if len(routes) > inst.K:
        k_note = f"  <-- UYARI: K aşımı ({len(routes)} > {inst.K})"

    print(
        f"{name:<18} | cost={cost:9.2f} | BKS={bks_str:>8} | "
        f"gap={gap_str:>8} | routes={len(routes):2d}/{inst.K:<2d} | "
        f"time={elapsed_ms:6.2f} ms{k_note}"
    )


def test_benchmarks_and_medidrone():
    print("\n--- Clarke–Wright Benchmark & MediDrone Sonuçları ---")
    for name in BENCHMARKS:
        run_instance_check(name, has_sol=True)
    run_instance_check("medidrone_s19409", has_sol=False)


if __name__ == "__main__":
    test_handcrafted_small_instances()
    test_benchmarks_and_medidrone()
    print("\nTüm Clarke–Wright testleri başarıyla tamamlandı.")
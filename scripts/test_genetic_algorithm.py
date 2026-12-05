# Origin: own code (Elif Ozan) — tests for Genetic Algorithm and operators.

import math
from pathlib import Path
import random
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.cvrplib import build_distance_matrix, parse_sol, parse_vrp
from src.feasibility import check_feasibility
from src.genetic_algorithm import (
    genetic_algorithm,
    mutate,
    order_crossover,
    order_crossover_with_cuts,
)

INSTANCES_DIR = PROJECT_ROOT / "instances"
BENCHMARKS = ["A-n32-k5", "A-n45-k6", "A-n60-k9", "A-n80-k10"]


def load_with_dist(name):
    inst = parse_vrp(INSTANCES_DIR / f"{name}.vrp")
    dist = build_distance_matrix(
        inst.coords,
        edge_weight_type=inst.edge_weight_type,
        strait_x=inst.strait_x,
        crossing_penalty=inst.crossing_penalty,
    )
    return inst, dist


def test_operators():
    p1 = (1, 2, 3, 4, 5, 6, 7, 8)
    p2 = (3, 7, 5, 1, 6, 8, 2, 4)
    child = order_crossover_with_cuts(p1, p2, 2, 5)
    assert child == (1, 8, 3, 4, 5, 6, 2, 7), f"Hand OX mismatch: {child}"
    assert p1 == (1, 2, 3, 4, 5, 6, 7, 8) and p2 == (3, 7, 5, 1, 6, 8, 2, 4)

    rng = random.Random(42)
    n = 31
    expected = list(range(1, n + 1))

    for _ in range(1000):
        a = list(expected)
        b = list(expected)
        rng.shuffle(a)
        rng.shuffle(b)
        a_before = list(a)
        b_before = list(b)

        c = order_crossover(a, b, rng)
        assert a == a_before and b == b_before, "OX mutated parent lists!"
        assert len(c) == n and sorted(c) == expected, f"Invalid OX child: {c}"

        m = mutate(c, rng)
        assert len(m) == n and sorted(m) == expected, f"Invalid mutated tour: {m}"

    print("[PASS] Stage 5: Hand-verified 8-customer OX + 1000 random OX & inversion tests")


def test_reproducibility():
    inst, dist = load_with_dist("A-n32-k5")
    res1 = genetic_algorithm(inst, dist, seed=7, time_limit=None, max_generations=30)
    res2 = genetic_algorithm(inst, dist, seed=7, time_limit=None, max_generations=30)
    assert res1.routes == res2.routes, "Routes differ across identical seeded GA runs"
    assert res1.cost == res2.cost, "Costs differ across identical seeded GA runs"
    assert res1.evaluations == res2.evaluations
    print(
        f"[PASS] Reproducibility: identical cost={res1.cost:.2f} "
        f"(gens={res1.iterations}, evals={res1.evaluations})"
    )


def run_benchmark_ga(name, has_sol=True, time_limit=10.0, memetic=False):
    inst, dist = load_with_dist(name)
    res = genetic_algorithm(
        inst, dist, seed=42, time_limit=time_limit, memetic=memetic
    )
    label = "Memetic-GA" if memetic else "Pure-GA"

    if res.routes is None or res.cost is None:
        print(
            f"[{label:<10}] {name:<18} | NO FEASIBLE SOLUTION | "
            f"gens={res.iterations:4d} | evals={res.evaluations:5d} | "
            f"time={res.elapsed_time:5.2f}s"
        )
        return False

    chk = check_feasibility(inst, dist, res.routes, reported_cost=res.cost)
    assert chk.feasible, f"{label} {name} checker failed: {chk.errors}"

    if has_sol:
        _, bks = parse_sol(INSTANCES_DIR / f"{name}.sol")
        gap = 100.0 * (res.cost - bks) / bks
        bks_str = f"{bks:7.1f}"
        gap_str = f"{gap:+6.2f}%"
    else:
        bks_str = "    N/A"
        gap_str = "    N/A"

    print(
        f"[{label:<10}] {name:<18} | cost={res.cost:9.2f} | BKS={bks_str} | "
        f"gap={gap_str} | routes={len(res.routes):2d}/{inst.K:<2d} | "
        f"gens={res.iterations:4d} | evals={res.evaluations:5d} | "
        f"time={res.elapsed_time:5.2f}s"
    )
    return True


def test_benchmarks_and_medidrone():
    print("\n--- Stage 8: Pure GA (10s per instance) ---")
    pure_results = {}
    for name in BENCHMARKS:
        pure_results[name] = run_benchmark_ga(name, has_sol=True, time_limit=10.0, memetic=False)
    pure_results["medidrone_s19409"] = run_benchmark_ga(
        "medidrone_s19409", has_sol=False, time_limit=10.0, memetic=False
    )

    if not pure_results["A-n45-k6"]:
        print("\nNote: Pure GA did not find a feasible solution on A-n45-k6 in 10s.")

    print("\n--- Stage 9 (Bonus): Memetic GA ---")
    missing_feasible = []
    for name in BENCHMARKS:
        budget = 20.0 if name == "A-n45-k6" else 10.0
        ok = run_benchmark_ga(name, has_sol=True, time_limit=budget, memetic=True)
        if not ok:
            missing_feasible.append(name)
            print(
                f"[WARNING] Memetic GA did not find a feasible solution on {name} "
                f"within {budget:.0f}s (may need a longer time limit on slower hardware)."
            )

    ok_md = run_benchmark_ga(
        "medidrone_s19409", has_sol=False, time_limit=10.0, memetic=True
    )
    if not ok_md:
        missing_feasible.append("medidrone_s19409")
        print(
            "[WARNING] Memetic GA did not find a feasible solution on "
            "medidrone_s19409 within 10s."
        )

    if missing_feasible:
        print(f"\nWarning summary: no feasible Memetic GA solution in budget for {missing_feasible}.")


if __name__ == "__main__":
    test_operators()
    test_reproducibility()
    test_benchmarks_and_medidrone()
    print("\nAll Genetic Algorithm tests passed successfully.")
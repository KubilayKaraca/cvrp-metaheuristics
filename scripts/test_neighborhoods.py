# Origin: own code (Kubilay Karaca)

import math
from pathlib import Path
import random
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.clarke_wright import clarke_wright_savings
from src.cvrplib import build_distance_matrix, parse_vrp
from src.evaluation import total_cost
from src.neighborhoods import (
    apply_relocate,
    apply_swap,
    apply_two_opt,
    apply_two_opt_star,
    prefix_loads,
    relocate_delta,
    swap_delta,
    two_opt_delta,
    two_opt_star_delta,
)

INSTANCES_DIR = PROJECT_ROOT / "instances"


def verify_instance_deltas(instance_name, trials_per_move=400, seed=42):
    inst = parse_vrp(INSTANCES_DIR / f"{instance_name}.vrp")
    dist = build_distance_matrix(
        inst.coords,
        edge_weight_type=inst.edge_weight_type,
        strait_x=inst.strait_x,
        crossing_penalty=inst.crossing_penalty,
    )
    base_routes = clarke_wright_savings(inst, dist)
    base_routes.append([])
    base_loads = [sum(inst.demands[c] for c in r) for r in base_routes]
    base_cost = total_cost(base_routes, dist)

    rng = random.Random(seed)
    non_empty = [i for i, r in enumerate(base_routes) if len(r) > 0]
    multi_node = [i for i, r in enumerate(base_routes) if len(r) >= 2]

    for _ in range(trials_per_move):
        r1 = rng.choice(non_empty)
        p1 = rng.randrange(len(base_routes[r1]))
        if rng.random() < 0.35 and len(base_routes[r1]) >= 2:
            r2 = r1
            candidates = [p for p in range(len(base_routes[r1])) if p != p1]
            p2 = rng.choice(candidates)
        else:
            r2 = rng.choice([r for r in range(len(base_routes)) if r != r1])
            p2 = rng.randrange(len(base_routes[r2]) + 1)

        delta, new_l1, new_l2 = relocate_delta(
            base_routes, base_loads, r1, p1, r2, p2, dist, inst.demands
        )

        routes_copy = [list(r) for r in base_routes]
        loads_copy = list(base_loads)
        apply_relocate(routes_copy, loads_copy, r1, p1, r2, p2, inst.demands)

        actual_delta = total_cost(routes_copy, dist) - base_cost
        assert math.isclose(delta, actual_delta, rel_tol=1e-9, abs_tol=1e-6), (
            f"{instance_name} relocate delta mismatch: {delta} != {actual_delta}"
        )
        assert loads_copy[r1] == new_l1 and loads_copy[r2] == new_l2
        recomputed_loads = [sum(inst.demands[c] for c in r) for r in routes_copy]
        assert loads_copy == recomputed_loads

    for _ in range(trials_per_move):
        r1, r2 = rng.sample(non_empty, 2)
        p1 = rng.randrange(len(base_routes[r1]))
        p2 = rng.randrange(len(base_routes[r2]))

        delta, new_l1, new_l2 = swap_delta(
            base_routes, base_loads, r1, p1, r2, p2, dist, inst.demands
        )

        routes_copy = [list(r) for r in base_routes]
        loads_copy = list(base_loads)
        apply_swap(routes_copy, loads_copy, r1, p1, r2, p2, inst.demands)

        actual_delta = total_cost(routes_copy, dist) - base_cost
        assert math.isclose(delta, actual_delta, rel_tol=1e-9, abs_tol=1e-6), (
            f"{instance_name} swap delta mismatch: {delta} != {actual_delta}"
        )
        assert loads_copy[r1] == new_l1 and loads_copy[r2] == new_l2
        recomputed_loads = [sum(inst.demands[c] for c in r) for r in routes_copy]
        assert loads_copy == recomputed_loads

    for _ in range(trials_per_move):
        r = rng.choice(multi_node)
        i, j = sorted(rng.sample(range(len(base_routes[r])), 2))

        delta = two_opt_delta(base_routes, r, i, j, dist)

        routes_copy = [list(rt) for rt in base_routes]
        apply_two_opt(routes_copy, r, i, j)

        actual_delta = total_cost(routes_copy, dist) - base_cost
        assert math.isclose(delta, actual_delta, rel_tol=1e-9, abs_tol=1e-6), (
            f"{instance_name} 2-opt delta mismatch: {delta} != {actual_delta}"
        )

    prefs = [prefix_loads(r, inst.demands) for r in base_routes]
    for _ in range(trials_per_move):
        r1, r2 = rng.sample(range(len(base_routes)), 2)
        p1 = rng.randrange(len(base_routes[r1]) + 1)
        p2 = rng.randrange(len(base_routes[r2]) + 1)

        delta, new_l1, new_l2 = two_opt_star_delta(
            base_routes, base_loads, r1, p1, r2, p2, prefs[r1], prefs[r2], dist
        )

        routes_copy = [list(r) for r in base_routes]
        loads_copy = list(base_loads)
        apply_two_opt_star(routes_copy, loads_copy, r1, p1, r2, p2, inst.demands)

        actual_delta = total_cost(routes_copy, dist) - base_cost
        assert math.isclose(delta, actual_delta, rel_tol=1e-9, abs_tol=1e-6), (
            f"{instance_name} 2-opt* delta mismatch: {delta} != {actual_delta}"
        )
        assert loads_copy[r1] == new_l1 and loads_copy[r2] == new_l2
        recomputed_loads = [sum(inst.demands[c] for c in r) for r in routes_copy]
        assert loads_copy == recomputed_loads

    print(
        f"[PASS] {instance_name}: {trials_per_move}x4 rastgele hamle delta ve yük testleri geçti."
    )


if __name__ == "__main__":
    verify_instance_deltas("A-n32-k5", trials_per_move=400, seed=42)
    verify_instance_deltas("medidrone_s19409", trials_per_move=400, seed=42)
    print("Tüm komşuluk delta testleri başarıyla geçti.")
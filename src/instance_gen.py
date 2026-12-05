# Origin: own code (Kubilay Karaca)
"""
Synthetic CVRP instance generator and TSPLIB/CVRPLIB file writers.

Design decisions:
    - Reproducibility: generate_instance creates its own isolated
      random.Random(seed) instance without touching global RNG state.
    - Geometry & demands: depot is placed at the center of [0, coord_max]^2;
      customers have integer coordinates in [0, coord_max] and integer demands
      in [demand_min, demand_max] with demand_max <= Q.
    - Fleet size: K = ceil(sum(q_i) / Q) + 1 (consistent with the MediDrone
      project specification).
    - Tiny ground-truth convention (Task 2c): coord_max = 100 (EUC_2D integer
      distances), demand_range = (1, 30), Q = 50, seed = 19409 + n.
"""

import math
from pathlib import Path
import random

from src.cvrplib import VRPInstance


def _format_num(value):
    """Format whole floats cleanly as integers for CVRPLIB output."""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def generate_instance(
    n,
    seed,
    Q=50,
    coord_max=100,
    demand_range=(1, 30),
    name=None,
):
    """
    Generate a random Euclidean (EUC_2D) CVRP instance in memory.

    Time complexity: O(n).
    """
    low_q, high_q = demand_range
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n}.")
    if low_q < 1 or high_q < low_q:
        raise ValueError(f"Invalid demand_range: {demand_range}.")
    if high_q > Q:
        raise ValueError(
            f"Max demand ({high_q}) must not exceed vehicle capacity Q ({Q})."
        )

    rng = random.Random(seed)

    center = float(coord_max // 2) if coord_max % 2 == 0 else coord_max / 2.0
    coords = [(center, center)]
    demands = [0]

    for _ in range(n):
        x = float(rng.randint(0, coord_max))
        y = float(rng.randint(0, coord_max))
        q = rng.randint(low_q, high_q)
        coords.append((x, y))
        demands.append(q)

    total_demand = sum(demands)
    K = math.ceil(total_demand / Q) + 1
    inst_name = name if name is not None else f"gen_n{n}_s{seed}"

    return VRPInstance(
        name=inst_name,
        n=n,
        Q=int(Q),
        K=int(K),
        coords=coords,
        demands=demands,
        edge_weight_type="EUC_2D",
    )


def write_vrp(instance, path):
    """Write a VRPInstance in TSPLIB/CVRPLIB format readable by parse_vrp."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"NAME : {instance.name}",
        "TYPE : CVRP",
        f"DIMENSION : {instance.n + 1}",
        f"EDGE_WEIGHT_TYPE : {instance.edge_weight_type}",
        f"CAPACITY : {instance.Q}",
        f"VEHICLES : {instance.K}",
    ]
    if instance.edge_weight_type.upper() == "EUC_2D_BOSPHORUS":
        lines.append(f"STRAIT_X : {_format_num(instance.strait_x)}")
        lines.append(f"CROSSING_PENALTY : {_format_num(instance.crossing_penalty)}")

    lines.append("NODE_COORD_SECTION")
    for idx, (x, y) in enumerate(instance.coords, start=1):
        lines.append(f"{idx} {_format_num(x)} {_format_num(y)}")

    lines.append("DEMAND_SECTION")
    for idx, q in enumerate(instance.demands, start=1):
        lines.append(f"{idx} {int(q)}")

    lines.extend(["DEPOT_SECTION", "1", "-1", "EOF"])
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_sol(routes, cost, path):
    """Write a CVRP solution in CVRPLIB .sol format readable by parse_sol."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    for route_idx, route in enumerate(routes, start=1):
        nodes_str = " ".join(str(int(c)) for c in route)
        lines.append(f"Route #{route_idx}: {nodes_str}")
    lines.append(f"Cost {_format_num(cost)}")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
# Origin: own code (Kubilay Karaca)
"""
Shared I/O helpers for Task 7 experiments, summaries, and visualizations.

Provides:
    - load_instance(name, crossing_penalty=None): loads instances/<name>.vrp
      and builds its distance matrix (optionally overriding crossing_penalty
      for the MediDrone no-penalty ablation).
    - load_bks(name): returns the reference BKS from instances/<name>.sol if
      present, otherwise None.
"""

from pathlib import Path

from src.cvrplib import build_distance_matrix, parse_sol, parse_vrp

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INSTANCES_DIR = PROJECT_ROOT / "instances"
RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = PROJECT_ROOT / "figures"
REPORT_TABLES_DIR = PROJECT_ROOT / "report" / "tables"

MAIN_INSTANCES = [
    "A-n32-k5",
    "A-n45-k6",
    "A-n60-k9",
    "A-n80-k10",
    "medidrone_s19409",
]


def load_instance(name, crossing_penalty=None):
    """Load VRPInstance and build its distance matrix."""
    inst = parse_vrp(INSTANCES_DIR / f"{name}.vrp")
    penalty = inst.crossing_penalty if crossing_penalty is None else float(crossing_penalty)
    dist = build_distance_matrix(
        inst.coords,
        edge_weight_type=inst.edge_weight_type,
        strait_x=inst.strait_x,
        crossing_penalty=penalty,
    )
    return inst, dist


def load_bks(name):
    """Return Best-Known Solution cost from instances/<name>.sol, or None."""
    sol_path = INSTANCES_DIR / f"{name}.sol"
    if not sol_path.exists():
        return None
    _, cost = parse_sol(sol_path)
    return float(cost)
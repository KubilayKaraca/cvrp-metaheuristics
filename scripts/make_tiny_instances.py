# Origin: own code (Kubilay Karaca)
"""Generate tiny CVRP instances (n = 7, 8, 9, 10, 11, 12) and verify round-trip VRP parsing."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.cvrplib import parse_vrp
from src.instance_gen import generate_instance, write_vrp

INSTANCES_DIR = PROJECT_ROOT / "instances"
TEAM_SEED = 19409
TINY_SIZES = [7, 8, 9, 10, 11, 12]


def main():
    for n in TINY_SIZES:
        seed = TEAM_SEED + n
        name = f"tiny_n{n}"
        inst = generate_instance(
            n=n,
            seed=seed,
            Q=50,
            coord_max=100,
            demand_range=(1, 30),
            name=name,
        )
        vrp_path = INSTANCES_DIR / f"{name}.vrp"
        write_vrp(inst, vrp_path)

        loaded = parse_vrp(vrp_path)
        assert loaded.n == inst.n, f"{name}: n mismatch"
        assert loaded.Q == inst.Q, f"{name}: Q mismatch"
        assert loaded.K == inst.K, f"{name}: K mismatch"
        assert loaded.coords == inst.coords, f"{name}: coords mismatch"
        assert loaded.demands == inst.demands, f"{name}: demands mismatch"
        assert loaded.edge_weight_type == inst.edge_weight_type
        assert max(loaded.demands) <= loaded.Q

        print(
            f"[PASS] Generated & verified {vrp_path.name}: "
            f"seed={seed}, n={loaded.n}, sum_q={sum(loaded.demands)}, "
            f"Q={loaded.Q}, K={loaded.K}"
        )


if __name__ == "__main__":
    main()
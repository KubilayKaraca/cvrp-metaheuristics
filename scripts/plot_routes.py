# Origin: own code (Elif Ozan)
"""
MediDrone Istanbul route visualization and Bosphorus-crossing analysis (Task 7).

Crossing definition:
    - Side of node v: Europe if x_v < strait_x (500), else Asia (x_v >= 500).
      The depot at (500, 500) lies on the Asian side.
    - Every route's edge list includes depot-to-first and last-to-depot edges:
      (0, c_1), (c_1, c_2), ..., (c_m, 0).
    - crossing_edges: number of edges connecting a European and an Asian node.
    - crossing_routes: number of routes with >= 1 crossing edge.
    - asia_only_routes: routes whose customers are all on the Asian side
      (0 crossing edges).
    - europe_only_routes: routes whose customers are all on the European side
      (crosses Bosphorus twice to leave and return to the Asian-side depot).
    - mixed_routes: routes visiting customers on both sides of the Bosphorus.

No-penalty comparison:
    Runs Tabu Search with crossing_penalty=0 as a single seeded run (seed=1)
    for equal budget (default 60s) on the same coordinates to quantify how the
    Bosphorus penalty reshapes routes. The result is cached to
    results/medidrone_nopenalty_route.json (or quick_medidrone_nopenalty_route.json
    in --quick mode) so redrawing the figure does not re-run the 60s search;
    pass --rerun-no-penalty to force recomputation. Metrics are saved to
    results/medidrone_crossings.csv.
"""

import argparse
import csv
import json
from pathlib import Path
import sys

import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.evaluation import total_cost
from src.experiment_io import FIGURES_DIR, RESULTS_DIR, load_instance
from src.feasibility import check_feasibility
from src.tabu_search import tabu_search

INSTANCE_NAME = "medidrone_s19409"


def analyze_crossings(routes, coords, strait_x):
    """Compute Bosphorus crossing statistics for a list of routes."""
    def is_europe(node):
        return coords[node][0] < strait_x

    crossing_edges = 0
    crossing_routes = 0
    asia_only_routes = 0
    europe_only_routes = 0
    mixed_routes = 0

    for route in routes:
        if not route:
            continue
        seq = [0] + list(route) + [0]
        r_cross = sum(
            1 for a, b in zip(seq[:-1], seq[1:]) if is_europe(a) != is_europe(b)
        )
        crossing_edges += r_cross
        if r_cross > 0:
            crossing_routes += 1

        eu_count = sum(1 for c in route if is_europe(c))
        if eu_count == 0:
            asia_only_routes += 1
        elif eu_count == len(route):
            europe_only_routes += 1
        else:
            mixed_routes += 1

    return {
        "total_routes": sum(1 for r in routes if r),
        "crossing_edges": crossing_edges,
        "crossing_routes": crossing_routes,
        "asia_only_routes": asia_only_routes,
        "europe_only_routes": europe_only_routes,
        "mixed_routes": mixed_routes,
    }


def draw_panel(ax, inst, routes, title):
    coords = inst.coords
    strait_x = inst.strait_x
    cmap = plt.get_cmap("tab20")

    ax.axvspan(0, strait_x, color="#e8f1fa", alpha=0.45, zorder=0)
    ax.axvspan(strait_x, 1000, color="#fdf0e6", alpha=0.45, zorder=0)
    ax.axvline(strait_x, color="#444444", linestyle="--", linewidth=1.4, zorder=1)
    ax.text(
        strait_x + 12,
        960,
        "Bosphorus (x = 500)",
        rotation=90,
        va="top",
        ha="left",
        fontsize=8.5,
        color="#333333",
    )
    ax.text(25, 965, "Europe (x < 500)", fontsize=9, fontweight="bold", color="#1f4e79")
    ax.text(975, 965, "Asia (x >= 500)", fontsize=9, fontweight="bold", ha="right", color="#9c4a1a")

    for idx, route in enumerate(routes):
        if not route:
            continue
        color = cmap(idx % 20)
        seq = [0] + list(route) + [0]
        xs = [coords[node][0] for node in seq]
        ys = [coords[node][1] for node in seq]
        ax.plot(xs, ys, color=color, linewidth=1.35, alpha=0.85, zorder=2)
        ax.scatter(
            xs[1:-1],
            ys[1:-1],
            color=color,
            s=22,
            edgecolors="white",
            linewidths=0.4,
            zorder=3,
        )

    ax.scatter(
        [coords[0][0]],
        [coords[0][1]],
        marker="*",
        s=220,
        color="black",
        edgecolors="white",
        linewidths=0.8,
        zorder=5,
        label="Depot (500, 500)",
    )

    ax.set_xlim(0, 1000)
    ax.set_ylim(0, 1000)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title(title, fontsize=10)
    ax.grid(True, linestyle=":", alpha=0.35)


def main():
    parser = argparse.ArgumentParser(description="Plot MediDrone routes and Bosphorus crossings.")
    parser.add_argument("--best-routes", type=Path, default=RESULTS_DIR / "best_routes.json")
    parser.add_argument(
        "--no-penalty-time",
        type=float,
        default=60.0,
        help="Time budget (s) for the single-seed crossing_penalty=0 TS comparison run.",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Read quick_best_routes.json, run 2s no-penalty comparison, save quick_* outputs.",
    )
    parser.add_argument(
        "--rerun-no-penalty",
        action="store_true",
        help="Force re-running the single-seed P=0 Tabu Search comparison instead of loading cache.",
    )
    args = parser.parse_args()

    is_quick = args.quick or args.best_routes.name.startswith("quick_")
    prefix = "quick_" if is_quick else ""
    best_json = (RESULTS_DIR / "quick_best_routes.json") if args.quick else args.best_routes
    no_pen_time = 2.0 if args.quick else args.no_penalty_time

    inst, dist_pen = load_instance(INSTANCE_NAME)
    _, dist_nopen = load_instance(INSTANCE_NAME, crossing_penalty=0.0)

    best_data = json.loads(best_json.read_text(encoding="utf-8"))
    md_entry = best_data.get(INSTANCE_NAME, {})

    panels = []
    csv_rows = []

    for alg, label in (("TabuSearch", "Tabu Search (P = 150)"), ("MemeticGA", "Memetic GA (P = 150)")):
        if alg not in md_entry:
            print(f"[WARNING] {alg} best route for {INSTANCE_NAME} not found in {best_json}.")
            continue
        routes = md_entry[alg]["routes"]
        cost = float(total_cost(routes, dist_pen))
        euclid_cost = float(total_cost(routes, dist_nopen))
        chk = check_feasibility(inst, dist_pen, routes, reported_cost=cost)
        assert chk.feasible, f"{alg} MediDrone solution infeasible: {chk.errors}"

        stats = analyze_crossings(routes, inst.coords, inst.strait_x)
        panels.append(
            (
                routes,
                f"{label}\nCost = {cost:.1f} | Crossing routes = {stats['crossing_routes']}/{stats['total_routes']}",
            )
        )
        csv_rows.append(
            {
                "scenario": f"{alg}_P150",
                "crossing_penalty": inst.crossing_penalty,
                "cost_penalized": f"{cost:.2f}",
                "cost_euclidean": f"{euclid_cost:.2f}",
                **stats,
            }
        )

    nopen_cache = RESULTS_DIR / f"{prefix}medidrone_nopenalty_route.json"
    nopen_routes = None
    nopen_cost = None

    if nopen_cache.exists() and not args.rerun_no_penalty:
        cached = json.loads(nopen_cache.read_text(encoding="utf-8"))
        nopen_routes = cached["routes"]
        nopen_cost = float(total_cost(nopen_routes, dist_nopen))
        print(f"Loaded cached no-penalty comparison (TS, P = 0, single run seed=1) from {nopen_cache}")
    else:
        print(f"Running no-penalty comparison (TS, P = 0, single run seed=1, {no_pen_time:.1f}s)...")
        ts_nopen = tabu_search(inst, dist_nopen, seed=1, time_limit=no_pen_time)
        if ts_nopen.routes is not None:
            nopen_routes = [[int(c) for c in r] for r in ts_nopen.routes]
            nopen_cost = float(ts_nopen.cost)
            RESULTS_DIR.mkdir(parents=True, exist_ok=True)
            nopen_cache.write_text(
                json.dumps(
                    {
                        "seed": 1,
                        "time_budget_s": no_pen_time,
                        "cost_euclidean": nopen_cost,
                        "routes": nopen_routes,
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )

    if nopen_routes is not None:
        chk0 = check_feasibility(inst, dist_nopen, nopen_routes, reported_cost=nopen_cost)
        assert chk0.feasible, f"No-penalty TS infeasible: {chk0.errors}"
        stats0 = analyze_crossings(nopen_routes, inst.coords, inst.strait_x)
        cost_if_pen = float(total_cost(nopen_routes, dist_pen))
        panels.append(
            (
                nopen_routes,
                f"Tabu Search (No Penalty, P = 0, single run)\n"
                f"Euclid = {nopen_cost:.1f} | Crossing routes = {stats0['crossing_routes']}/{stats0['total_routes']}",
            )
        )
        csv_rows.append(
            {
                "scenario": "TabuSearch_P0_single_run",
                "crossing_penalty": 0.0,
                "cost_penalized": f"{cost_if_pen:.2f}",
                "cost_euclidean": f"{nopen_cost:.2f}",
                **stats0,
            }
        )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = RESULTS_DIR / f"{prefix}medidrone_crossings.csv"
    fieldnames = [
        "scenario",
        "crossing_penalty",
        "cost_penalized",
        "cost_euclidean",
        "total_routes",
        "crossing_edges",
        "crossing_routes",
        "asia_only_routes",
        "europe_only_routes",
        "mixed_routes",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_rows)

    print("\n=== MediDrone Bosphorus Crossing Summary ===")
    for row in csv_rows:
        print(
            f"{row['scenario']:<24} | cost(P=150)={row['cost_penalized']:>8} | "
            f"euclid={row['cost_euclidean']:>8} | routes={row['total_routes']:2d} | "
            f"cross_edges={row['crossing_edges']:2d} | cross_routes={row['crossing_routes']:2d} | "
            f"Asia-only={row['asia_only_routes']:2d}, Europe-only={row['europe_only_routes']:2d}, "
            f"Mixed={row['mixed_routes']:2d}"
        )

    fig, axes = plt.subplots(1, len(panels), figsize=(5.8 * len(panels), 5.6))
    if len(panels) == 1:
        axes = [axes]
    for ax, (routes, title) in zip(axes, panels):
        draw_panel(ax, inst, routes, title)

    fig.tight_layout()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    png_path = FIGURES_DIR / f"{prefix}medidrone_routes.png"
    pdf_path = FIGURES_DIR / f"{prefix}medidrone_routes.pdf"
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)
    print(f"\nSaved MediDrone route maps to {png_path} and {pdf_path}, metrics to {csv_path}.")


if __name__ == "__main__":
    main()
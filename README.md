<!-- Origin: written by Claude (AI). See ai_usage.md, Section 5. -->
# medidrone-cvrp

CMP3005 Term Project – Capacitated Vehicle Routing Problem (CVRP) for MediDrone Istanbul:
Clarke–Wright savings, Genetic Algorithm (giant tour + Split) and Tabu Search, evaluated on
CVRPLIB benchmarks and on our own team instance.

## Requirements

- Python 3.10+ with `numpy` and `matplotlib` (`pip install -r requirements.txt`)
- A LaTeX distribution with `latexmk` (only needed to build the PDF report)

## Milestone 1 – rebuild everything with one command

1. Put the real names and student IDs in `team.json` and set `"placeholder": false`.
2. Run:

```bash
bash scripts/build_m1.sh
```

This runs, in order:

| Step | Script | Output |
|---|---|---|
| Team seed | `src/team_seed.py` | printed seed calculation |
| Instance generation | `src/generate_medidrone.py` | `instances/medidrone_s<seed>.vrp` (+ `.json`) |
| Triangle-inequality check | `src/check_metric.py` | `instances/medidrone_s<seed>_metric.json` |
| Instance map | `src/plot_instance.py` | `figures/medidrone_instance.pdf/.png` |
| Report numbers | `src/m1_values.py` | `report/m1/values.tex` |
| Report | `report/m1/m1.tex` | `report/m1/m1.pdf` |

Seed rule: `seed_mode` in `team.json` is `last4_number` (1234 → 1234, default) or
`last4_digits` (1234 → 1+2+3+4).

## Benchmarks (CVRPLIB Set A) – parser check

The four benchmark instances and their best-known solutions are in `instances/`
(`A-n32-k5`, `A-n45-k6`, `A-n60-k9`, `A-n80-k10`, each as `.vrp` and `.sol`).

- `src/cvrplib.py` reads `.vrp` and `.sol` files and builds the distance matrix:
  CVRPLIB instances (`EUC_2D`) use Euclidean distances rounded to the nearest integer;
  our MediDrone instance (`EUC_2D_BOSPHORUS`) uses real-valued Euclidean distances
  + 150 between the European (x < 500) and Asian (x ≥ 500) sides.
- `src/evaluation.py` computes the cost of a route and of a solution.

Run the checks (works from any folder):

```bash
python scripts/test_cvrplib.py
```

For each benchmark it checks n, Q, K, the depot demand, the distance matrix (zero diagonal,
symmetric) and the best-known solution (K routes, capacity, every customer exactly once), and
compares our cost with the `.sol` file (784, 944, 1354, 1763). It also checks the MediDrone
instance (n = 100, Q = 100, K = 18, Bosphorus penalty). Expected last line:
`Tüm benchmark ve MediDrone kontrolleri başarıyla geçti.`

## Feasibility checker

`src/feasibility.py` independently validates every reported solution (required by Section 5 of
the project description). From the routes alone it checks that

- every customer 1..n is visited exactly once (no duplicates, nothing missing),
- no route contains the depot (0) or an invalid id (also NumPy integer ids are accepted),
- the load of every route is at most Q,
- the number of non-empty routes is at most K (empty routes are ignored),
- the recomputed cost equals the reported cost.

It returns whether the solution is feasible, a list of error messages (each starting with a tag
such as `DUPLICATE:` or `OVERLOAD:`), the recomputed cost and the route loads.

Run its tests (works from any folder):

```bash
python scripts/test_feasibility.py
```

The best-known solutions of the four benchmarks must be feasible, and deliberately broken
solutions must be rejected with the right tag. Expected last line:
`Tüm feasibility checker testleri başarıyla geçti.`

## Clarke–Wright savings algorithm (Task 3)

`src/clarke_wright.py` implements the parallel savings algorithm of Clarke & Wright (1964):
every customer starts in its own route, the savings s(i, j) = d(0, i) + d(0, j) − d(i, j) are
sorted in decreasing order (ties by i, then j), and two routes are merged when i and j are at
route ends and the combined load is at most Q. Only positive savings are used. The fleet size
K is not enforced, so the result may use more than K routes. Time complexity: O(n² log n).

Run its tests (works from any folder):

```bash
python scripts/test_clarke_wright.py
```

It checks a small hand-calculated example (Q = 2 and Q = 4) and runs the algorithm on the four
benchmarks and the MediDrone instance; every result is validated by the feasibility checker.
Expected last line: `Tüm Clarke–Wright testleri başarıyla tamamlandı.`

| Instance | Cost | BKS | Gap | Routes / K |
|---|---|---|---|---|
| A-n32-k5 | 842 | 784 | +7.40% | 5 / 5 |
| A-n45-k6 | 997 | 944 | +5.61% | 7 / 6 (K exceeded) |
| A-n60-k9 | 1408 | 1354 | +3.99% | 9 / 9 |
| A-n80-k10 | 1840 | 1763 | +4.37% | 10 / 10 |
| MediDrone (seed 19409) | 17816.46 | – | – | 17 / 18 |

## Project layout

```
team.json            team members and student IDs (seed source)
src/                 Python source code
  cvrplib.py         CVRPLIB/TSPLIB reader (.vrp, .sol) and distance matrix
  evaluation.py      route cost and total cost of a solution
  feasibility.py     feasibility checker for reported solutions
  clarke_wright.py   Clarke–Wright savings algorithm
  distances.py       MediDrone distance (Euclidean + Bosphorus penalty)
instances/           CVRPLIB benchmarks (.vrp, .sol) and our MediDrone instance
figures/             plots
report/m1/           Milestone 1 report (LaTeX)
scripts/             build scripts and tests (test_cvrplib.py, test_feasibility.py,
                     test_clarke_wright.py)
ai_usage.md          log of AI-tool usage (for Appendix B)
```

Planned next: Tabu Search, GA with Split, experiment scripts.

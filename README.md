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

## Tabu Search (Task 5)

`src/neighborhoods.py` contains the four neighbourhood moves, each with an O(1) delta
evaluation: **relocate** (within or between routes), **swap** (between routes), **2-opt**
(within a route) and **2-opt\*** (exchange of route tails).

`src/tabu_search.py` starts from the Clarke–Wright solution and, in every iteration, applies the
best admissible move. Main design decisions (details in the file header):

- tabu list of (customer, route) pairs with a random tenure in [7, 12];
- aspiration: a tabu move is allowed if it gives a feasible solution better than the best found;
- capacity and fleet size are handled with adaptive penalties:
  f = cost + λ · overload + μ · max(0, routes − K);
- stopping: `time_limit` (seconds), `max_iterations` and/or `max_no_improve`;
- the best feasible solution is returned together with its convergence history.

Time complexity: O(n²) candidate moves per iteration, each evaluated in O(1).

Run the tests and the Milestone 2 demo (each works from any folder):

```bash
python scripts/test_neighborhoods.py   # every delta is compared with a full recomputation
python scripts/test_tabu_search.py     # small example, benchmarks, MediDrone, reproducibility (~40 s)
python scripts/demo_m2.py              # Clarke–Wright vs. tabu search on A-n32-k5 (~10 s)
```

Example output of `demo_m2.py` (seed 42, 10 s):

| Algorithm | Cost | Gap | Routes / K |
|---|---|---|---|
| Clarke–Wright | 842 | 7.40% | 5 / 5 |
| Tabu Search | 784 | 0.00% | 5 / 5 |

With a time limit the number of iterations depends on the computer, so results on the larger
instances can differ between runs; with `max_iterations` a seeded run is fully reproducible.

## Split and Genetic Algorithm (Task 4)

`src/split.py` decodes a giant tour (a permutation of all customers without route delimiters)
into routes:

- `split_basic`: the classical Split of Prins (2004) – shortest path in a DAG over the tour
  positions, unlimited fleet and hard capacity Q; O(n·L) time, where L is the maximum number of
  customers per route;
- `split`: the version used by the genetic algorithm – at most K routes, and capacity overload
  is allowed with the penalty λ · (overload), with λ = the largest distance in the instance by
  default; O(K·n·L) time.

`src/genetic_algorithm.py` implements the genetic algorithm on giant tours: one individual from
Clarke–Wright and random permutations as the initial population, binary tournament selection,
order crossover (OX), inversion mutation, generational replacement with elitism and rejection of
duplicate tours. With `memetic=True` every child is improved by a short relocate/swap local
search that reuses the moves of `src/neighborhoods.py`; this memetic GA is the configuration for
the experiments, the pure GA (`memetic=False`) is kept for comparison. The design decisions,
references and complexity are described at the top of each file.

Run the tests (each works from any folder):

```bash
python scripts/test_split.py              # Split on a small example, best-known tours and random tours
python scripts/test_genetic_algorithm.py  # operators, reproducibility, benchmarks and MediDrone (~2 min)
```

Expected last lines: `All Split tests passed successfully.` and
`All Genetic Algorithm tests passed successfully.`

Example output of `test_genetic_algorithm.py` (seed 42; 10 s per instance, 20 s for the
memetic GA on A-n45-k6):

| Instance | Pure GA | Memetic GA | BKS |
|---|---|---|---|
| A-n32-k5 | 829 | 784 | 784 |
| A-n45-k6 | 1260 | 1009 | 944 |
| A-n60-k9 | 1408 | 1400 | 1354 |
| A-n80-k10 | 1840 | 1834 | 1763 |
| MediDrone (seed 19409) | 17816.46 | 17642.91 | – |

All solutions have at most K routes and are validated by the feasibility checker. As with tabu
search, results under a time limit depend on the computer; with `max_generations` a seeded run
is fully reproducible.

## Project layout

```
team.json            team members and student IDs (seed source)
src/                 Python source code
  cvrplib.py         CVRPLIB/TSPLIB reader (.vrp, .sol) and distance matrix
  evaluation.py      route cost and total cost of a solution
  feasibility.py     feasibility checker for reported solutions
  clarke_wright.py   Clarke–Wright savings algorithm
  neighborhoods.py   relocate, swap, 2-opt and 2-opt* moves with delta evaluation
  tabu_search.py     tabu search metaheuristic
  split.py           giant tour <-> routes, Split decoders (classical and fleet-limited)
  genetic_algorithm.py  genetic algorithm (giant tour + Split, optional memetic local search)
  distances.py       MediDrone distance (Euclidean + Bosphorus penalty)
instances/           CVRPLIB benchmarks (.vrp, .sol) and our MediDrone instance
figures/             plots
report/m1/           Milestone 1 report (LaTeX)
scripts/             build scripts, tests (test_cvrplib.py, test_feasibility.py,
                     test_clarke_wright.py, test_neighborhoods.py, test_tabu_search.py,
                     test_split.py, test_genetic_algorithm.py)
                     and the Milestone 2 demo (demo_m2.py)
ai_usage.md          log of AI-tool usage (for Appendix B)
```

Planned next: small instances with exact optima, experiment scripts.

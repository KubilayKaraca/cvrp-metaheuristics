<!-- Origin: written by Claude (AI). See ai_usage.md, Section 5. -->
# medidrone-cvrp

CMP3005 Term Project – Capacitated Vehicle Routing Problem (CVRP) for MediDrone Istanbul:
Clarke–Wright savings, Genetic Algorithm (giant tour + Split) and Tabu Search, evaluated on
CVRPLIB benchmarks and on our own team instance.

## Requirements

- Python 3.10+ with `numpy`, `scipy` and `matplotlib` (`pip install -r requirements.txt`)
- A LaTeX distribution (MiKTeX or TeX Live; only needed to build the PDF reports)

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

## Tiny instances with exact optimum (Task 2c)

`src/instance_gen.py` generates random instances and writes them as `.vrp` and `.sol` files.
The tiny instances `instances/tiny_n7.vrp` … `tiny_n12.vrp` use the rule: depot at (50, 50),
customer coordinates 0–100 (EUC_2D), demands 1–30, Q = 50, K = ⌈Σq / Q⌉ + 1 and
seed = 19409 + n.

`src/exact.py` solves them to optimality: Held–Karp dynamic programming gives the shortest
route for every capacity-feasible subset of customers, and a set-partitioning DP picks the best
split into at most K routes; O(2ⁿ·n²) + O(K·3ⁿ) time, limited to n ≤ 12.

Run, in this order (each works from any folder):

```bash
python scripts/make_tiny_instances.py   # writes instances/tiny_n7.vrp … tiny_n12.vrp
python scripts/test_exact.py            # exact solver tests; writes the optima to instances/tiny_n*.sol
python scripts/run_tiny.py              # Clarke–Wright, tabu search, memetic GA -> results/tiny_results.csv (~3 min)
```

`test_exact.py` checks the solver on a hand-calculated example, against an independent brute
force on tiny_n7, with the feasibility checker, and against the heuristics. `run_tiny.py` runs
tabu search and the memetic GA with seeds 1–10 and the same time budget (1.5 s per run).

Results (`results/tiny_results.csv`):

| Instance | K | Optimum | Clarke–Wright | Tabu search at optimum | Memetic GA at optimum |
|---|---|---|---|---|---|
| tiny_n7 | 3 | 302 | 302 (optimal) | 10/10 | 10/10 |
| tiny_n8 | 4 | 409 | 419 | 10/10 | 10/10 |
| tiny_n9 | 4 | 370 | 370 (optimal) | 10/10 | 10/10 |
| tiny_n10 | 5 | 397 | 404 | 10/10 | 10/10 |
| tiny_n11 | 4 | 372 | 372 (optimal) | 10/10 | 10/10 |
| tiny_n12 | 7 | 516 | 529 | 10/10 | 10/10 |

Both metaheuristics start from Clarke–Wright, so on tiny_n7, tiny_n9 and tiny_n11 reaching the
optimum is already given by the starting solution; tiny_n8, tiny_n10 and tiny_n12 are the
informative cases.

## Complexity analysis (Task 6)

`scripts/measure_complexity.py` generates instances with n = 25, 50, 100, 200 (and 400 with
`--include-400`), Q = 100, demands 1–30 and coordinates 0–1000, and measures

- the time per iteration of tabu search and per generation of the pure and the memetic GA
  (population 30), using the difference (T(2M) − T(M)) / M to remove the start-up cost, median
  of 3 repeats;
- the time to evaluate all relocate moves of a solution with the O(1) delta and with a full
  re-evaluation (copy + `total_cost`).

It prints the hardware, writes `results/complexity.csv` and draws
`figures/complexity_loglog.png` and `.pdf` with the fitted log–log slopes.

```bash
python scripts/measure_complexity.py --include-400   # several minutes
```

Slopes from our run (n = 25 … 400):

| Measurement | Measured slope | Theory |
|---|---|---|
| Tabu search, per iteration | 2.02 | 2 |
| Pure GA, per generation | 1.66 | 2 |
| Memetic GA, per generation | 1.96 | 2 |
| Relocate moves with delta | 2.00 | 2 |
| Relocate moves with full re-evaluation | 2.91 | 3 |
| Speed-up of delta over full re-evaluation | 0.91 | 1 |

At n = 400 the delta evaluation is about 80 times faster than the full re-evaluation. Measured
times depend on the computer; the slopes should be similar on other machines.

## Experiments (Task 7)

Protocol (`scripts/run_experiments.py`): the four benchmarks and the MediDrone instance;
Clarke–Wright once per instance; tabu search and the memetic GA with seeds 1–10 and the same
wall-clock budget per instance (30 s for n ≤ 50, 60 s otherwise, start-up included). Every
solution is validated by the feasibility checker. Results are written after every run, so an
interrupted experiment continues where it stopped when the same command is run again.

Run, in this order (each works from any folder):

```bash
python scripts/run_experiments.py                         # main experiment (~80 min)
python scripts/summarize_results.py                       # summary table
python scripts/plot_convergence.py --instance A-n45-k6    # convergence curves
python scripts/plot_routes.py                             # MediDrone route maps and crossings (~1 min)
python scripts/parameter_study.py --study all             # tabu tenure and GA mutation rate (~17 min)
python scripts/stat_tests.py                              # Wilcoxon and Mann–Whitney tests (needs scipy)
```

| Script | Output |
|---|---|
| `run_experiments.py` | `results/experiments.csv` (one row per run), `results/convergence.csv` (best cost over time), `results/best_routes.json` (best solution per instance and algorithm), `results/hardware.txt` |
| `summarize_results.py` | `results/summary.csv` (best, mean, standard deviation, gaps, runtime) and `report/tables/results_table.tex` |
| `plot_convergence.py` | `figures/convergence_A-n45-k6.png` and `.pdf` |
| `plot_routes.py` | `figures/medidrone_routes.png` and `.pdf`, `results/medidrone_crossings.csv`, `results/medidrone_nopenalty_route.json` |
| `parameter_study.py` | `results/param_tenure.csv`, `results/param_mutation.csv`, `figures/param_tenure.png`, `figures/param_mutation.png` (and `.pdf`) |
| `stat_tests.py` | `results/stat_tests.csv` |

Notes:

- `--quick` (`run_experiments.py`, `plot_routes.py`, `parameter_study.py`) runs a short test with
  2 seeds and 2 s per run and writes `quick_*` files; the other scripts read them with
  `--input results/quick_….csv`. The `quick_*` files are not part of the results.
- A route crosses the Bosphorus if it has an edge between the two sides (x < 500 and x ≥ 500);
  the depot at (500, 500) counts as Asian, so every route to European customers crosses twice.
- `plot_routes.py` also solves the MediDrone instance once without the crossing penalty (tabu
  search, seed 1, 60 s) for comparison; the result is cached, and `--rerun-no-penalty` repeats it.
- `stat_tests.py` pairs tabu search and the GA by (instance, seed) for the Wilcoxon test and uses
  relative differences, because the instances differ in scale; the per-instance Mann–Whitney
  tests need no pairing.

### Results of our run

Hardware: desktop PC with an AMD Ryzen 7 9800X3D (8 cores, 4.70 GHz) and 32 GB RAM, Windows 11
(64-bit), Python 3.12.10. The code is single-threaded, so every run uses one core.

Summary (`results/summary.csv`; best / mean ± standard deviation over 10 seeds, mean gap to
the BKS in parentheses). All 100 tabu search and GA runs returned a feasible solution.

| Instance | BKS | Clarke–Wright | Tabu search | Memetic GA |
|---|---|---|---|---|
| A-n32-k5 | 784 | 842 (7.40 %) | 784 / 784.0 ± 0.0 (0.00 %) | 784 / 784.0 ± 0.0 (0.00 %) |
| A-n45-k6 | 944 | 997, 7 routes > K (infeasible) | 944 / 947.8 ± 7.2 (0.40 %) | 951 / 969.2 ± 10.6 (2.67 %) |
| A-n60-k9 | 1354 | 1408 (3.99 %) | 1354 / 1364.4 ± 11.9 (0.77 %) | 1354 / 1357.7 ± 5.1 (0.27 %) |
| A-n80-k10 | 1763 | 1840 (4.37 %) | 1823 / 1826.9 ± 3.0 (3.62 %) | 1794 / 1815.2 ± 10.4 (2.96 %) |
| MediDrone (seed 19409) | – | 17816.46 | 17376.72 / 17434.79 ± 52.29 | 17341.54 / 17405.51 ± 47.56 |

Mean number of tabu search iterations / GA generations per run: 32290 / 1003 (A-n32-k5),
15890 / 504 (A-n45-k6), 16966 / 552 (A-n60-k9), 9720 / 313 (A-n80-k10), 5627 / 185 (MediDrone).

Statistical tests (`results/stat_tests.csv`): over all 50 (instance, seed) pairs the Wilcoxon
signed-rank test on the relative differences finds no overall difference (p = 0.80). Per
instance (Mann–Whitney U): tabu search is better on A-n45-k6 (p < 0.001), the memetic GA is
better on A-n80-k10 (p = 0.003); A-n60-k9 (p = 0.12) and MediDrone (p = 0.47) show no
significant difference, and on A-n32-k5 both always reach 784.

Bosphorus crossings (`results/medidrone_crossings.csv`): the best tabu search and GA solutions
and the run without the penalty all use 17 routes, of which 8 serve only European customers
(2 crossings each, 16 crossing edges), 9 serve only Asian customers and none serve both sides.
The 52 European customers have a total demand of 774, so at least ⌈774 / 100⌉ = 8 routes must
cross; all three solutions use this minimum.

Parameter study (A-n45-k6, 5 seeds, 30 s; mean gap ± standard deviation):

| Tabu tenure | 3–5 | 7–12 (default) | 15–20 | 25–30 |
|---|---|---|---|---|
| Gap | 1.99 ± 1.17 % | 0.38 ± 0.64 % | 0.00 ± 0.00 % | 0.00 ± 0.00 % |

| GA mutation rate | 0.05 | 0.20 (default) | 0.50 |
|---|---|---|---|
| Gap | 2.61 ± 1.59 % | 2.65 ± 0.60 % | 2.42 ± 2.02 % |

## Final report and presentation

The final report is `report/final/main.pdf`. Its LaTeX sources are in `report/final/`
(`main.tex`, `sections/01_intro.tex` … `sections/07_appendices.tex`, `references.bib`); it uses the
figures in `figures/` and the numbers in `results/` produced by the scripts above. To rebuild it:

```bash
cd report/final
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

The presentation is `report/slides/MediDrone_Istanbul_CVRP_Presentation.pptx` (16 slides). Its
Morph transitions need PowerPoint 2019 or later; older versions and other programs show a fade
instead.

How AI tools were used for the code, the reports and the slides is stated in Appendix B of the
report and logged in detail in `ai_usage.md`.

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
  instance_gen.py    random instance generator, .vrp and .sol writers
  exact.py           exact solver for small instances (Held–Karp + set-partitioning DP)
  experiment_io.py   shared helpers for the experiment scripts
  distances.py       MediDrone distance (Euclidean + Bosphorus penalty)
instances/           CVRPLIB benchmarks (.vrp, .sol), our MediDrone instance and the tiny
                     instances with their exact optima (tiny_n7 … tiny_n12)
results/             raw results (CSV, JSON)
figures/             plots
report/m1/           Milestone 1 report (LaTeX)
report/final/        final report (LaTeX sources and main.pdf)
report/slides/       presentation slides (.pptx)
report/tables/       LaTeX tables generated from the results
scripts/             build scripts, tests (test_cvrplib.py, test_feasibility.py,
                     test_clarke_wright.py, test_neighborhoods.py, test_tabu_search.py,
                     test_split.py, test_genetic_algorithm.py, test_exact.py),
                     the Milestone 2 demo (demo_m2.py), tiny instances (make_tiny_instances.py,
                     run_tiny.py), complexity measurements (measure_complexity.py) and the
                     experiments (run_experiments.py, summarize_results.py,
                     plot_convergence.py, plot_routes.py, parameter_study.py, stat_tests.py)
ai_usage.md          log of AI-tool usage (for Appendix B)
```

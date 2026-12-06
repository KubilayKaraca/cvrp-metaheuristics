# AI-Tool Usage Log (basis for Appendix B)

This file is the basis for **Appendix B – AI-tool usage statement** of the final report.
Section 7 of the project description requires Appendix B to state **which tools** were used,
**for which parts**, and to give **2–3 example prompts**. It also requires that we cite all
external sources and clearly mark which parts of the code are our own and which are adapted.
Add a row to the detailed log (Section 6) every time an AI tool is used.

## 1. Tools used

| Tool | Provider |
|---|---|
| Claude | Anthropic |
| Gemini | Google |

No other AI tools (e.g. ChatGPT, Copilot) have been used so far.

Update (2026-12-05): Gemini (Google) was used to draft the final report (see Sections 2, 5 and 6).

## 2. Parts of the project and how AI was used

| Part of the project | Tool | How the AI tool was used | Done by the team |
|---|---|---|---|
| Understanding the project description | Claude | Explanation of the tasks, requirements and concepts; work plan | — |
| Project organisation | Claude | Guidance on repository setup and division of work | Repository set up by the team |
| Milestone 1 – instance generator, map, build scripts | Claude | Code written by Claude (see Section 5) | Output checked by the team (total demand, K) |
| Milestone 1 – report | Claude | First draft written by Claude; writing plan, suggested sources and prompts; concept explanations; feedback on our text; grammar correction | Report rewritten by the team, each member writing one section (see Section 6) |
| CVRPLIB parser and cost check (Task 2a) | Claude | Step-by-step plan, list of topics to learn, concept explanations, review of our code; no code used | Code written by the team (Kubilay Karaca) |
| Feasibility checker (Section 5 of the description) | Claude | Step-by-step plan, list of topics to learn, review of our code; no code used | Code written by the team (Tuana Pektaş) |
| Clarke–Wright savings algorithm (Task 3) | Claude | Step-by-step plan, list of topics to learn, a hand-calculated test example (expected routes and costs), review of our code; no code used | Code written by the team (Elif Ozan) |
| Tabu Search with relocate, swap, 2-opt and 2-opt* moves (Task 5) | Claude | Step-by-step plan, list of topics to learn, delta formulas, review of our code; no code used | Code written by the team (Kubilay Karaca: neighbourhood moves, their tests and the demo; Zehra Gebeş: tabu search and its tests); no AI tool used for writing the code |
| Planning of the remaining work | Claude | Division of the remaining work into four parts, schedule until the final submission, check of the parts against the deliverables in Section 5 of the description | Division of work decided by the team |
| Genetic Algorithm with giant tour and Split (Task 4) | Claude | Step-by-step plan, list of topics to learn, design suggestions (fleet-limited Split with penalised capacity, default penalty, operators, replacement, optional memetic local search), review of our code; no code used | Code written by the team (Kubilay Karaca: Split; Tuana Pektaş: Split tests; Zehra Gebeş: genetic algorithm; Elif Ozan: genetic algorithm tests); no AI tool used for writing the code |
| Tiny instances with exact optimum and complexity analysis (Task 2c, Task 6) | Claude | Step-by-step plan, list of topics to learn, suggested settings (tiny-instance parameters and seeds, difference method for timing), review of our code; no code used | Code written by the team (Kubilay Karaca: instance generator, tiny instances, exact solver; Zehra Gebeş: exact solver tests; Tuana Pektaş: tiny-instance experiment; Elif Ozan: complexity measurements); no AI tool used for writing the code |
| Experiments, tables and plots (Task 7) | Claude | Step-by-step plan, list of topics to learn with suggested sources, design suggestions (incremental saving and resume, quick mode, definition of a Bosphorus crossing, no-penalty comparison, pairing for the statistical tests), review of our code; no code used | Code written by the team (Kubilay Karaca: shared helpers and experiment runner; Tuana Pektaş: summary table and convergence plot; Elif Ozan: route map and parameter study; Zehra Gebeş: statistical tests); no AI tool used for writing the code |
| Final report drafting, editing & LaTeX formatting | Gemini; Claude | Gemini: LaTeX skeleton/layout setup, first drafts of the report sections, and English polishing. Claude: review of the report against our code, result files, and the project description; no report text written, apart from the small corrections of 2026-12-06 listed in the row below | Team edited the drafts in their own words, corrected claims against the codebase and CSV outputs, and verified all figures, tables, and proofs (all figures, tables, and results produced by our own scripts) |
| Presentation slides | Claude | First draft of the slides and speaker notes (Claude Slides artifact) at the team's request; later, in the team's edited .pptx: low-resolution or placeholder figures replaced by the original figure files, file structure repaired, broken duplicate slides removed, mixed-up Clarke–Wright and Tabu Search slides restored, speaker notes re-added (later all removed at the team's request) | Slides edited by the team; all figures and numbers come from our own scripts and the report |
| Final report – small corrections (2026-12-06) | Claude | At the team's request: how two bugs in Section 6.5 were found corrected to match this log; "(Section 6.4)" reference and "in future extensions" added in Section 6.3; "subtours" changed to "subsequences" in Section 3.3; four sources from Section 7 cited in Section 2 and added to the references; README and slides rows and Claude's role in Appendix B updated | All other report text as described in the row above |
| README | Claude | README written and updated by Claude (commands, project layout, result summaries); commands checked in a clean copy of the repository | Covers only team-written scripts and our own result files |
| Speech script for the presentation | Claude | First draft of a speech script (who presents which slide) in a Claude Docs document | Edited by the team; each presenter is responsible for their part |

## 3. Example prompts

1. "In the TSP → CVRP reduction, why do we choose K = 1, and why is choosing a large Q not enough on its own? Explain briefly, do not write text." (original in Turkish)
2. "This is the section we wrote. Do not rewrite it; only list the logical errors, missing steps and missed edge cases." (original in Turkish)
3. "Let us complete the remaining stages of the project together. If you need any information, ask me—for example, ask who wrote each code file." (original in Turkish)

## 4. Responsibility

As required by Section 7, the team is fully responsible for the correctness of everything
submitted, including any AI-assisted text, proofs and code, and every member must be able
to explain every part of the report and code during the oral defense.

## 5. File origin

Every file in the repository, and who or what produced it.

**Code and scripts**

| File | Origin |
|---|---|
| `src/team_seed.py` | Written by Claude (AI) |
| `src/distances.py` | Written by Claude (AI) |
| `src/generate_medidrone.py` | Written by Claude (AI) |
| `src/check_metric.py` | Written by Claude (AI) |
| `src/plot_instance.py` | Written by Claude (AI) |
| `src/m1_values.py` | Written by Claude (AI) |
| `src/cvrplib.py` | Own code (Kubilay Karaca) – CVRPLIB parser, distance matrix, .sol reader |
| `scripts/test_cvrplib.py` | Own code (Kubilay Karaca) – compares computed costs with the .sol files |
| `src/evaluation.py` | Own code (Kubilay Karaca) – route cost and total cost (moved out of `src/cvrplib.py`) |
| `src/feasibility.py` | Own code (Tuana Pektaş) – feasibility checker (customers, depot/invalid ids, capacity, number of routes, cost) |
| `scripts/test_feasibility.py` | Own code (Tuana Pektaş) – positive and negative tests for the feasibility checker |
| `src/clarke_wright.py` | Own code (Elif Ozan) – Clarke–Wright savings algorithm (parallel version) |
| `scripts/test_clarke_wright.py` | Own code (Elif Ozan) – small hand-calculated test (example values from Claude's plan) and runs on the benchmarks and the MediDrone instance |
| `src/neighborhoods.py` | Own code (Kubilay Karaca) – relocate, swap, 2-opt and 2-opt* moves with O(1) delta evaluation |
| `src/tabu_search.py` | Own code (Zehra Gebeş) – tabu search starting from Clarke–Wright, with tabu list, aspiration and adaptive penalties |
| `scripts/test_neighborhoods.py` | Own code (Kubilay Karaca) – random-move tests comparing each delta with a full recomputation |
| `scripts/test_tabu_search.py` | Own code (Zehra Gebeş) – tests on a small example, the benchmarks and the MediDrone instance, and a reproducibility test |
| `scripts/demo_m2.py` | Own code (Kubilay Karaca) – Milestone 2 demo on A-n32-k5 (Clarke–Wright and tabu search) |
| `src/split.py` | Own code (Kubilay Karaca), Split adapted from Prins (2004) – giant-tour conversion, classical Split and fleet-limited Split with penalised capacity |
| `scripts/test_split.py` | Own code (Tuana Pektaş) – tests for both Split versions: small example, best-known solutions of the benchmarks, random tours |
| `src/genetic_algorithm.py` | Own code (Zehra Gebeş), adapted from Prins (2004) and Eiben & Smith (2015) – genetic algorithm with tournament selection, order crossover, inversion mutation, elitism, duplicate rejection and optional memetic local search |
| `scripts/test_genetic_algorithm.py` | Own code (Elif Ozan) – operator tests (hand-checked crossover example), reproducibility test, runs on the benchmarks and the MediDrone instance |
| `src/instance_gen.py` | Own code (Kubilay Karaca) – random instance generator and writers for .vrp and .sol files |
| `scripts/make_tiny_instances.py` | Own code (Kubilay Karaca) – generates the tiny instances (n = 7, 8, 9) and checks that they read back correctly |
| `src/exact.py` | Own code (Kubilay Karaca), method from Held & Karp (1962) – exact solver for small instances (Held–Karp route costs and set-partitioning DP) |
| `scripts/test_exact.py` | Own code (Zehra Gebeş) – tests for the exact solver (hand example, independent brute force on n = 7, comparison with the heuristics) and writing of the optimal .sol files |
| `scripts/run_tiny.py` | Own code (Tuana Pektaş) – tiny-instance experiment: Clarke–Wright, tabu search and memetic GA with 10 seeds and equal time budget |
| `scripts/measure_complexity.py` | Own code (Elif Ozan) – time per iteration/generation for growing n, delta vs. full re-evaluation, log–log plot and slopes |
| `src/experiment_io.py` | Own code (Kubilay Karaca) – shared helpers: load an instance with its distance matrix, read the best-known cost, folder paths, list of the main instances |
| `scripts/run_experiments.py` | Own code (Kubilay Karaca) – main experiment: Clarke–Wright, tabu search and memetic GA, 10 seeds, equal time budgets, incremental saving and resume, `--quick` mode |
| `scripts/summarize_results.py` | Own code (Tuana Pektaş) – summary table (best, mean, standard deviation, gaps, runtime) as CSV, console table and LaTeX rows |
| `scripts/plot_convergence.py` | Own code (Tuana Pektaş) – convergence curves (every seed and the median) for one instance |
| `scripts/plot_routes.py` | Own code (Elif Ozan) – MediDrone route maps, Bosphorus-crossing statistics and comparison with a run without the crossing penalty |
| `scripts/parameter_study.py` | Own code (Elif Ozan) – parameter study: tabu tenure and GA mutation rate on A-n45-k6 |
| `scripts/stat_tests.py` | Own code (Zehra Gebeş) – Wilcoxon signed-rank and Mann–Whitney U tests between tabu search and the memetic GA |
| `scripts/build_m1.sh` | Written by Claude (AI) |

**External data (not modified)**

| File | Origin |
|---|---|
| `instances/A-n32-k5.vrp`, `A-n45-k6.vrp`, `A-n60-k9.vrp`, `A-n80-k10.vrp` | CVRPLIB, Set A (Augerat et al., 1995); downloaded by the team |
| `instances/A-n32-k5.sol`, `A-n45-k6.sol`, `A-n60-k9.sol`, `A-n80-k10.sol` | CVRPLIB best-known solutions; downloaded by the team |

**Generated output (produced by running the AI-written code above)**

| File | Produced by |
|---|---|
| `instances/medidrone_s19409.vrp` | `src/generate_medidrone.py` – our team instance |
| `instances/medidrone_s19409.json` | `src/generate_medidrone.py` – same instance with extra details |
| `instances/medidrone_current.txt` | `src/generate_medidrone.py` – name of the current instance |
| `instances/medidrone_s19409_metric.json` | `src/check_metric.py` – triangle-inequality check |
| `figures/medidrone_instance.png`, `figures/medidrone_instance.pdf` | `src/plot_instance.py` – map of the instance |
| `report/m1/values.tex` | `src/m1_values.py` – numbers used in the draft report |
| `report/m1/m1.pdf` | `scripts/build_m1.sh` – compiled first draft of the Milestone 1 report |

**Generated output (produced by running our own code)**

| File | Produced by |
|---|---|
| `instances/tiny_n7.vrp`, `tiny_n8.vrp`, `tiny_n9.vrp` | `scripts/make_tiny_instances.py` – tiny instances (seed = 19409 + n) |
| `instances/tiny_n7.sol`, `tiny_n8.sol`, `tiny_n9.sol` | `scripts/test_exact.py` – exact optimum of each tiny instance |
| `results/tiny_results.csv` | `scripts/run_tiny.py` – raw results of the tiny-instance experiment |
| `results/complexity.csv` | `scripts/measure_complexity.py` – measured times and delta speed-up |
| `figures/complexity_loglog.png`, `figures/complexity_loglog.pdf` | `scripts/measure_complexity.py` – log–log plot |
| `instances/tiny_n10.vrp`, `tiny_n11.vrp`, `tiny_n12.vrp` | `scripts/make_tiny_instances.py` – additional tiny instances (seed = 19409 + n) |
| `instances/tiny_n10.sol`, `tiny_n11.sol`, `tiny_n12.sol` | `scripts/test_exact.py` – exact optimum of each additional tiny instance |
| `results/experiments.csv`, `results/convergence.csv`, `results/best_routes.json`, `results/hardware.txt` | `scripts/run_experiments.py` – raw results of the main experiment (one row per run), convergence data, best solutions, hardware |
| `results/summary.csv`, `report/tables/results_table.tex` | `scripts/summarize_results.py` – summary table |
| `figures/convergence_A-n45-k6.png`, `.pdf` | `scripts/plot_convergence.py` – convergence curves |
| `figures/medidrone_routes.png`, `.pdf`, `results/medidrone_crossings.csv`, `results/medidrone_nopenalty_route.json` | `scripts/plot_routes.py` – MediDrone route maps, crossing statistics, cached run without the penalty |
| `results/param_tenure.csv`, `results/param_mutation.csv`, `figures/param_tenure.png`, `figures/param_mutation.png` (and `.pdf`) | `scripts/parameter_study.py` – parameter study |
| `results/stat_tests.csv` | `scripts/stat_tests.py` – statistical tests |

**Documents and configuration**

| File | Origin |
|---|---|
| `report/m1/m1.tex` | Written by Claude (AI) – first draft of the Milestone 1 report |
| `README.md` | Written by Claude (AI) |
| `requirements.txt` | Written by Claude (AI) |
| `.gitignore` | Written by Claude (AI) |
| `team.json` | Written by Claude (AI); names and student IDs provided by the team |
| `ai_usage.md` | Written by Claude (AI) from information provided by the team; each member checks their own rows |
| `report/final/main.tex`, `report/final/sections/*.tex`, `report/final/references.bib` | Drafted with Gemini (AI), edited by the team |
| `report/final/sections/07_appendices.tex` – slides row of Table 10 and the sentence on Claude's role in the final-report row | Written by Claude (AI) at the team's request (2026-12-06) |
| Presentation slides (`MediDrone_Istanbul_CVRP_Presentation_2.pptx`, the team's edited version before the animations; replaced by the file below and not in the repository) | First draft and speaker notes by Claude (AI), edited by the team |
| `report/slides/MediDrone_Istanbul_CVRP_Presentation.pptx` | Final presentation (the version of `MediDrone_Istanbul_CVRP_Presentation_2.pptx` with Morph animations): first draft, speaker notes (later removed at the team's request), figure and file fixes and animations by Claude (AI); slides edited by the team |
| `report/final/sections/02_theory.tex` – citations of four sources and the two short sentences that carry them (Step B, Section 2.3); `report/final/references.bib` – the entries `chen2023survey`, `chiarandini2009vrp`, `maji_opendsa_hc_tsp`, `wissow2022reduction` | Added by Claude (AI) at the team's request (2026-12-06) |
| `report/final/sections/06_discussion.tex` – in Section 6.5 the description of how the parser-penalty and NumPy-ID bugs were found; in Section 6.3 "(Section 6.4)" and "in future extensions"; label of Section 6.4. `report/final/sections/03_methodology.tex` – the word "subsequences" | Corrected by Claude (AI) at the team's request (2026-12-06); rest of the text as above |
| `report/final/sections/07_appendices.tex` – README row of Table 10, updated slides row and Claude's role in the final-report row | Written by Claude (AI) at the team's request (2026-12-06) |

The code files and `m1.tex` also carry an origin note in their first lines. Files that we
write ourselves or adapt from published pseudocode will be added to this section and marked
the same way (own / adapted from …).

## 6. Detailed log

| Date | Member | Tool | Part of the project | Type of use |
|---|---|---|---|---|
| 2026-11-16 | Kubilay Karaca | Claude | Project description | Explanation of the tasks and requirements; work plan |
| 2026-11-16 | Kubilay Karaca | Claude | Project organisation | Guidance on repository setup and division of work |
| 2026-11-16 | Kubilay Karaca | Claude | Milestone 1 | Drafting of the instance generator, plotting and build scripts, the reduction sketches and the LaTeX report |
| 2026-11-16 | Kubilay Karaca | Claude | Milestone 1 | Revision of the draft to the scope required by the guideline |
| 2026-11-17 | Kubilay Karaca | Claude | Milestone 1 | Update of the team table, seed and instance after a fourth member joined |
| 2026-11-17 | Kubilay Karaca | Claude | Milestone 1 | Writing plan for the team: outline and division of the report, suggested sources and prompts for each section; explanation of the definitions of Hamiltonian Cycle, TSP (decision) and Bin Packing |
| 2026-11-17 | Tuana Pektaş | Claude | M1 – Section 1 (problem definitions, references) | Section written by the member using the AI-generated draft as a starting point and the AI-suggested sources; concept explanations, feedback and grammar correction with the prompts in Section 3 |
| 2026-11-18 | Zehra Gebeş | Claude | M1 – Section 2.1 Step A and 2.3 Composition | Section written by the member using the AI-generated draft as a starting point and the AI-suggested sources; concept explanations, feedback and grammar correction with the prompts in Section 3 |
| 2026-11-18 | Kubilay Karaca | Claude | M1 – Section 2.2 Step B and 2.4 Bin Packing | Section written by the member using the AI-generated draft as a starting point and the AI-suggested sources; concept explanations, feedback and grammar correction with the prompts in Section 3 |
| 2026-11-18 | Elif Ozan | Claude | M1 – Section 3 Seed, Section 4 Instance, merging | Section written by the member using the AI-generated draft as a starting point; instance and map produced with the AI-written generator; figures checked by the member (total demand, K); feedback on the merged report and grammar correction with the prompts in Section 3 |
| 2026-11-19 | Team | — | Milestone 1 | Report rewritten by the team based on the AI-assisted draft |
| 2026-11-22 | Kubilay Karaca | Claude | Benchmark parser (Task 2a) | Step-by-step plan for the parser and the cost check, list of topics to learn, instructions for downloading from CVRPLIB, explanation of which parts the guideline requires the team to do itself (no code) |
| 2026-11-22 | Kubilay Karaca | Claude | Benchmark parser (Task 2a) | Claude wrote a first version of the parser and a check script; both were removed at our request. The parser in the repository was written by Kubilay Karaca |
| 2026-11-22 | Kubilay Karaca | Claude | Benchmark parser (Task 2a) | Review of our own parser and test script on the four benchmarks (no code changes) |
| 2026-11-22 | Kubilay Karaca | Claude | Benchmark parser (Task 2a) | Review of our parser and test script (debugging): list of errors to fix – MediDrone distances without the Bosphorus penalty, test not runnable as a script, parsing and evaluation not separated, K not read, decimal costs, depot and missing-node checks, missing tests. All fixes made by Kubilay Karaca; no code from Claude |
| 2026-11-22 | Kubilay Karaca | Claude | Benchmark parser (Task 2a) | Second review after our fixes: all checks pass on the four benchmarks and on the MediDrone instance (no code changes) |
| 2026-11-22 | Kubilay Karaca | Claude | README | README section on the parser check and the project layout updated by Claude |
| 2026-11-23 | Tuana Pektaş | Claude | Feasibility checker | Explanation of the next step, list of topics to learn and a step-by-step plan for the checker and its tests (no code) |
| 2026-11-23 | Tuana Pektaş | Claude | Feasibility checker | Review of our checker and tests (debugging): all tests pass; one issue reported (NumPy integer ids are rejected as invalid). No code changes by Claude |
| 2026-11-24 | Tuana Pektaş | Claude | Feasibility checker | Second review after our fix (NumPy integer ids accepted, bool ids rejected, `src/evaluation.py` adapted to NumPy arrays): all 14 checker tests and the parser tests pass. No code changes by Claude |
| 2026-11-24 | Tuana Pektaş | Claude | README | README section on the feasibility checker, its test command and the project layout updated by Claude |
| 2026-11-25 | Elif Ozan | Claude | Clarke–Wright (Task 3) | Explanation of the next step, list of topics to learn and a step-by-step plan, including a hand-calculated test example with expected routes and costs (no code) |
| 2026-11-25 | Elif Ozan | Claude | Clarke–Wright (Task 3) | Review of our implementation and tests: all tests pass, results match an independent re-check of the same rules. No code changes by Claude |
| 2026-11-25 | Elif Ozan | Claude | Clarke–Wright (Task 3) | Second review after our changes (reference to Clarke & Wright 1964, design decisions and time complexity added as comments): all tests pass. No code changes by Claude |
| 2026-11-26 | Elif Ozan | Claude | README | README section on the Clarke–Wright algorithm, its test command, results table and the project layout updated by Claude |
| 2026-11-26 | Zehra Gebeş | Claude | Tabu Search (Task 5) | Explanation of the next step, list of topics to learn and a step-by-step plan for the neighbourhood moves (relocate, swap, 2-opt, 2-opt*), their delta formulas, the tabu search loop and the tests (no code) |
| 2026-11-27 | Zehra Gebeş | Claude | Tabu Search (Task 5) | Review of the neighbourhood moves, the tabu search, its tests and the M2 demo script: all tests pass; points to improve reported (unused no-improvement counter, missing comments on design decisions, references and complexity, demo not handling a run without a feasible solution). No code changes by Claude |
| 2026-11-28 | Kubilay Karaca | — | Tabu Search (Task 5) | Statement by Kubilay Karaca: the neighbourhood moves (`src/neighborhoods.py`), their tests (`scripts/test_neighborhoods.py`) and the demo script (`scripts/demo_m2.py`) were written by him without any AI tool |
| 2026-11-28 | Zehra Gebeş | — | Tabu Search (Task 5) | Statement by Zehra Gebeş (confirmed via Kubilay Karaca): the tabu search (`src/tabu_search.py`) and its tests (`scripts/test_tabu_search.py`) were written by her without any AI tool |
| 2026-11-28 | Kubilay Karaca | Claude | Tabu Search (Task 5) | Second review after our fixes (design decisions, references and complexity added as comments; max_no_improve stopping rule; demo handles a run without a feasible solution): all tests pass. No code changes by Claude |
| 2026-11-29 | Zehra Gebeş | Claude | README | README section on the tabu search, its test and demo commands, example results and the project layout updated by Claude |
| 2026-12-01 | Kubilay Karaca | Claude | Planning | Division of the remaining work into four parts, order and schedule until the final submission, check of the parts against the deliverables in Section 5 of the description |
| 2026-12-01 | Kubilay Karaca | Claude | Genetic Algorithm and Split (Task 4) | List of topics to learn with suggested sources, and a step-by-step plan for Split, the genetic algorithm and their tests (no code). Claude computed the capacity slack of each instance and suggested a fleet-limited Split with penalised capacity because of the small slack of A-n45-k6 |
| 2026-12-01 | Team | — | Genetic Algorithm and Split (Task 4) | Statement by the team (confirmed via Kubilay Karaca): `src/split.py` (Kubilay Karaca), `scripts/test_split.py` (Tuana Pektaş), `src/genetic_algorithm.py` (Zehra Gebeş) and `scripts/test_genetic_algorithm.py` (Elif Ozan) were written without any AI tool |
| 2026-12-02 | Kubilay Karaca | Claude | Genetic Algorithm and Split (Task 4) | Review of Split, the genetic algorithm and their tests: all tests pass. Points reported: the pure GA does not improve on its Clarke–Wright starting solution on A-n60-k9, A-n80-k10 and the MediDrone instance within 10 s (the memetic GA does); the cost of the memetic local search is missing from the complexity note; the memetic test may fail on slower computers. No code changes by Claude |
| 2026-12-02 | Kubilay Karaca | Claude | Genetic Algorithm and Split (Task 4) | Second review after our fixes (memetic GA named as the configuration for the experiments, complexity of the memetic local search added, memetic test turned into a warning with 20 s for A-n45-k6): all tests pass. One point reported: most of the design-decision notes at the top of `src/genetic_algorithm.py` were removed during the edit. No code changes by Claude |
| 2026-12-02 | Kubilay Karaca | Claude | README | README section on Split and the genetic algorithm, its test commands, example results and the project layout updated by Claude |
| 2026-12-02 | Kubilay Karaca | Claude | Tiny instances and complexity (Task 2c, Task 6) | Explanation of the next step, list of topics to learn with suggested sources, and a step-by-step plan (no code), including suggested tiny-instance settings (coordinates 0–100, demands 1–30, Q = 50, seed = 19409 + n), an independent brute-force check and the difference method for timing |
| 2026-12-02 | Team | — | Tiny instances and complexity (Task 2c, Task 6) | Statement by the team (confirmed via Kubilay Karaca): `src/instance_gen.py`, `scripts/make_tiny_instances.py` and `src/exact.py` (Kubilay Karaca), `scripts/test_exact.py` (Zehra Gebeş), `scripts/run_tiny.py` (Tuana Pektaş) and `scripts/measure_complexity.py` (Elif Ozan) were written without any AI tool |
| 2026-12-03 | Kubilay Karaca | Claude | Tiny instances and complexity (Task 2c, Task 6) | Review of the six files; all scripts run and all tests pass (exact solver equal to brute force on n = 7). Points reported: Clarke–Wright is already optimal on tiny_n7 and tiny_n9, so reaching the optimum there is trivial for tabu search and the GA (both start from Clarke–Wright); the measured slopes of the pure GA (1.54) and of the delta speed-up (0.76) are below the theory and need an explanation in the report; the summary print of `run_tiny.py` fails if an algorithm finds no feasible solution. No code changes by Claude |
| 2026-12-03 | Kubilay Karaca | Claude | Tiny instances and complexity (Task 2c, Task 6) | Second review after our fixes (tiny instances n = 10, 11, 12 added; summary print of `run_tiny.py` handles a run without a feasible solution) and of the output files: all tests pass, the tiny instances are reproduced exactly from their seeds, all results checked. Minor points reported: the docstrings of `make_tiny_instances.py` and `run_tiny.py` still mention only n = 7, 8, 9; the x-axis labels of the log–log plot overlap. No code changes by Claude |
| 2026-12-03 | Kubilay Karaca | Claude | README | README sections on the tiny instances with exact optimum and on the complexity analysis (commands in order, results tables, measured slopes) and the project layout updated by Claude |
| 2026-12-03 | Kubilay Karaca | Claude | Tiny instances and complexity (Task 2c, Task 6) | Third review after our fixes (docstrings of `make_tiny_instances.py` and `run_tiny.py` list n = 7–12; x-axis of the log–log plot labelled with the measured n values) and of the new measurement: the plot is readable and the slopes are close to the previous run. No open points. No code changes by Claude |
| 2026-12-04 | Kubilay Karaca | Claude | README | Slope table of the complexity section updated by Claude to the new measurement |
| 2026-12-04 | Kubilay Karaca | Claude | Experiments (Task 7) | Explanation of the next step, list of topics to learn with suggested sources, and a step-by-step plan for the experiment, summary, plot and test scripts (no code) |
| 2026-12-04 | Team | — | Experiments (Task 7) | Statement by the team (confirmed via Kubilay Karaca): `src/experiment_io.py` and `scripts/run_experiments.py` (Kubilay Karaca), `scripts/summarize_results.py` and `scripts/plot_convergence.py` (Tuana Pektaş), `scripts/plot_routes.py` and `scripts/parameter_study.py` (Elif Ozan) and `scripts/stat_tests.py` (Zehra Gebeş) were written without any AI tool; `scipy` was added to `requirements.txt` by the team |
| 2026-12-05 | Kubilay Karaca | Claude | Experiments (Task 7) | Review of the seven files by running every script in `--quick` mode: all scripts run, resume skips finished runs, tables and figures are produced. Points reported: the legend of the convergence plot covers part of the GA curve; the Mann–Whitney test returns p = nan when both algorithms give identical costs; the pooled medians and the raw-cost Wilcoxon test mix instances of different scale (the relative differences should be used); the no-penalty comparison uses a single seed. No code changes by Claude |
| 2026-12-05 | Kubilay Karaca | Claude | Experiments (Task 7) | Second review after our fixes (legend of the convergence plot moved above the plot; Mann–Whitney reports p = 1 for identical results; Wilcoxon test only on relative differences; no-penalty comparison labelled as a single run and cached): all scripts run in `--quick` mode, the cache is reused on the second run. No open points. No code changes by Claude |
| 2026-12-05 | Kubilay Karaca | Claude | README | README section on the experiments (protocol, commands in order, output files, notes on quick mode, crossing definition and statistical tests) and the project layout updated by Claude |
| 2026-12-05 | Kubilay Karaca | Claude | Experiments (Task 7) | Check of the full experiment outputs: 105 rows (Clarke–Wright once, tabu search and memetic GA with seeds 1–10 on five instances), no duplicates, all 100 metaheuristic runs feasible, every best solution re-validated with the feasibility checker, figures and statistics inspected. Claude also computed the total demand of the European customers of the MediDrone instance (774, so at least 8 routes must cross the Bosphorus). No code changes by Claude |
| 2026-12-05 | Kubilay Karaca | Claude | README | README subsection "Results of our run" (hardware, summary table, iterations, statistical tests, Bosphorus crossings, parameter study) written by Claude from our result files |
| 2026-12-05 | Kubilay Karaca | Claude | Experiments (Task 7) | Review of the change by Elif Ozan to `scripts/parameter_study.py` (value labels above the error bars, error bars clipped at zero, wider x-axis) and of the redrawn parameter plots: correct. No code changes by Claude |
| 2026-12-05 | Team | Gemini | Final report | Statement by the team (confirmed via Kubilay Karaca): the first drafts of the report sections in `report/final/` were written with Gemini (Google) and then edited by the team |
| 2026-12-05 | Kubilay Karaca | Claude | Final report | Review of the report against the result files, the code and the project description; no report text written by Claude. Points reported: some method descriptions do not match the code (memetic local search, mutation operator, tabu search swap, handling of the Clarke–Wright start in the GA, 2-opt* tabu attributes); the convergence paragraph contradicts the data; the timing instances are described as clustered; the hardware line lacks the CPU name and RAM; some claims are overstated; the personal reflection still contains a note asking the team to rewrite it; Appendix B does not match this log (Milestone 1 draft, drafting of the final report) |
| 2026-12-05 | Kubilay Karaca | Claude | Final report | Second review: ordered list of all points to fix, with file and line. New points: overstated claim about exact solvers in the introduction, 2-opt used only for improving moves and never tabu, duplicates rejected by giant tour (not by fitness), local-search condition in the GA pseudocode, "variance" used for the standard deviation, Split described as optimal and local search as repairing edge crossings in the discussion, gap claim for n = 80, intra-route swaps mentioned in the reflection. No report text written by Claude |
| 2026-12-05 | Team | Gemini | Final report | LaTeX skeleton, layout/table fixes, and English language polishing of the edited drafts |
| 2026-12-05 | Kubilay Karaca | Claude | Final report | Check after the team's corrections: all content points are fixed and match the code and the result files (convergence values, Split fallback, operators, hardware); the report compiles without overfull lines and the main text ends on page 16. Appendix B and Sections 2 and 6 of this log described the report as written by the team without a draft; at the team's request Claude restored the two rows on the Gemini drafts and the review in Section 6 and corrected Sections 2 and 6 (Gemini drafts, edited by the team). Appendix B is corrected by the team. No report text written by Claude |
| 2026-12-06 | Kubilay Karaca | Claude | Final report | Check of the corrected Appendix B against this log: the Gemini drafts, the review-only use of Claude and the example prompts now match; the report was compiled from a copy (19 pages, no overfull lines, main text ends on page 16, Appendix B table fits on one page). Point reported: Appendix B says the team "edited and rewrote" the drafts, while this log says the team edited them. No report text written by Claude |
| 2026-12-06 | Kubilay Karaca | Claude | Final report | Further checks of Appendix B and this log after the team's edits ("edited" instead of "rewrote", recompiled PDF): no changes by Claude |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | Answer to whether the guideline limits AI use for the slides (no separate rule; the general rule of Section 7 applies) and a suggested slide plan with speakers |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | At the team's request, first draft of the presentation written by Claude: 15 slides with speaker notes (Claude Slides artifact); figures and numbers taken from the report and the result files |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | Review of the team's edited .pptx: all numbers match the report; low-resolution figures replaced by the original files in `figures/`; file structure repaired (the file could not be opened by LibreOffice); two duplicate slides with incomplete redrawn charts removed; points reported (missing speaker notes, Swap description, highlighted tie in the results table, duplicate Bosphorus title) |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | Second review of the team's edited .pptx: figure placeholders replaced by the original figures; file structure repaired again; duplicate parameter slide with an incomplete chart removed; at the team's request, Clarke–Wright and Tabu Search slides restored (their content had been mixed up), cover line fixed and the speaker notes of the first draft re-added |
| 2026-12-06 | Kubilay Karaca | Claude | Final report (Appendix B) | At the team's request, Claude added the slides row to Table 10 of Appendix B, changed the sentence on Claude's role in the final-report row accordingly, recompiled the report and added these rows to this log |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | At the team's request, animations added to the .pptx: fade transition between slides and automatic fade-in of each slide's content in reading order (title first, then the rows of content); no slide content changed. Appendix B updated and the report recompiled |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | At the team's request, the animations of the .pptx replaced by more advanced ones: Morph transitions between all slides (titles stay in place; zoom out from the cover into the "0 vs 3,416" card; zoom into the "Metric CVRP-D" box and the "0.40%" card; boxes that turn into the boxes of the next slide), zoom-in entrance for cards, figures and tables, fade-in for text; fade transition as fallback for PowerPoint versions without Morph. No slide content changed |
| 2026-12-06 | Kubilay Karaca | Claude | Final report | Check of the report PDF recompiled by the team: 19 pages, latest Appendix B, text identical to the sources; no changes by Claude |
| 2026-12-06 | Kubilay Karaca | Claude | README | README updated by Claude: requirements (scipy added), new section on the final report (how to rebuild it) and the presentation, project layout; outdated "Planned next" line removed |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | Final deck with Morph animations placed in the repository as `report/slides/MediDrone_Istanbul_CVRP_Presentation.pptx` |
| 2026-12-06 | Kubilay Karaca | Claude | Final checks | Clean-copy check by Claude: all eight test scripts and the Milestone 2 demo run without errors from a fresh copy of the repository (Python 3.13); `summarize_results.py` and `stat_tests.py` reproduce `results/summary.csv`, `results/stat_tests.csv` and `report/tables/results_table.tex` exactly, and `test_exact.py` reproduces the optima of the tiny instances |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | Check of the team's edited .pptx (saved in PowerPoint): 16 slides, notes, Morph transitions, animations and high-resolution figures intact; the team's version placed in `report/slides/` in place of Claude's |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | At the team's request, first draft of a speech script for the presentation written by Claude (Claude Docs document "MediDrone Final Sunumu – Konuşma Metni"): who speaks on which slide, timing (about 13 minutes) and rehearsal notes; to be rewritten by each speaker in their own words |
| 2026-12-06 | Kubilay Karaca | Claude | Presentation | At the team's request, all speaker notes deleted from the .pptx (in the `CMP3005 Proje` folder and in `report/slides/`); no slide content changed |
| 2026-12-06 | Kubilay Karaca | Claude | Final checks | Check of the whole submission against the project description before the commit. Points reported: no explicit answer to "Why does industry accept algorithms without guarantees?"; "how did you find it" missing in the reflection; GA operators described but not justified; README and speech script not declared in Appendix B; four sources from Section 7 not cited; two rows on the slide files in Section 5 of this file out of date. No changes by Claude |
| 2026-12-06 | Kubilay Karaca | Claude | Final report | Check of the team's edits to Sections 3.3, 6.3 and 6.5: industry paragraph and operator justifications consistent with the results; the description of how the parser-penalty and NumPy-ID bugs were found did not match this log (rows of 2026-11-22 and 2026-11-23: both were reported in Claude's code reviews). No changes by Claude |
| 2026-12-06 | Kubilay Karaca | Claude | Final report | At the team's request, the points above fixed by Claude: Section 6.5 corrected to match this log; small wording fixes in Sections 3.3 and 6.3; OpenDSA, UNH, Chen (arXiv:2306.01826) and Chiarandini cited in Section 2 and added to `references.bib`; Appendix B: README row added, slides row updated (speech script, notes removed), Claude's role in the final-report row updated; report recompiled with BibTeX (19 pages, main text ends on page 16) |
| 2026-12-06 | Kubilay Karaca | Claude | ai_usage.md | At the team's request: outdated rows on the slide files (Section 5) and on Claude's role in the final report and the slides (Section 2) corrected; rows added to Sections 2, 5 and 6 |

## 7. External sources suggested by the AI tool

All of these must also appear in the reference list of the report if they were used.

| Source | Used for |
|---|---|
| CMP3005 project description (Sections 2, 4 and 7) | Problem definition, task requirements, instance rules |
| R. M. Karp, "Reducibility among combinatorial problems", 1972 | NP-completeness of Hamiltonian Cycle and TSP |
| M. R. Garey, D. S. Johnson, *Computers and Intractability*, 1979 | NP-completeness of Bin Packing |
| OpenDSA (Virginia Tech), "Reduction of Hamiltonian Cycle to Traveling Salesman" | Step A |
| UNH lecture note, "NP-completeness proof by reduction" (adapted from CLRS §34.5.4) | Step A |
| J. Erickson, *Algorithms*, chapter on NP-hardness | Composition of reductions |
| "Approximation Algorithms for Capacitated Vehicle Routing Problems: A Comprehensive Survey", arXiv:2306.01826 | Step B, Bin Packing connection |
| M. Chiarandini, vehicle routing lecture slides (DM204, University of Southern Denmark) | Bin Packing connection |
| CVRPLIB (galgos.inf.puc-rio.br/cvrplib), Set A – Augerat et al., 1995 | Benchmark instances and best-known solutions (Task 2a) |
| G. Clarke, J. W. Wright, "Scheduling of vehicles from a central depot to a number of delivery points", Operations Research 12(4), 568–581, 1964 | Clarke–Wright savings algorithm (Task 3) |
| F. Glover, "Tabu Search – Part I", ORSA Journal on Computing 1(3), 1989 | Tabu search (Task 5) |
| M. Gendreau, A. Hertz, G. Laporte, "A Tabu Search Heuristic for the Vehicle Routing Problem", Management Science 40(10), 1994 | Tabu search for the CVRP, adaptive capacity penalty (Task 5) |
| J.-Y. Potvin, J.-M. Rousseau, "An exchange heuristic for routeing problems with time windows", Journal of the Operational Research Society 46, 1995 | 2-opt* move (Task 5) |
| C. Prins, "A simple and effective evolutionary algorithm for the vehicle routing problem", Computers & Operations Research 31(12), 1985–2002, 2004 | Giant-tour representation, Split, genetic algorithm (Task 4) |
| A. E. Eiben, J. E. Smith, *Introduction to Evolutionary Computing*, 2nd ed., Springer, 2015 | Selection, crossover and mutation operators (Task 4) |
| T. Vidal, "Split algorithm in O(n) for the capacitated vehicle routing problem", Computers & Operations Research, 2016 | Faster Split (suggested; not used so far) |
| M. Held, R. M. Karp, "A dynamic programming approach to sequencing problems", Journal of SIAM 10(1), 196–210, 1962 | Exact solver for the tiny instances (Task 2c) |
| P. Toth, D. Vigo (eds.), *Vehicle Routing: Problems, Methods, and Applications*, 2nd ed., SIAM, 2014 | Exact methods (suggested; listed in the project description) |
| D. S. Johnson, "A Theoretician's Guide to the Experimental Analysis of Algorithms", 2002 | Design and reporting of the experiments (Task 7) |
| F. Wilcoxon, "Individual Comparisons by Ranking Methods", Biometrics Bulletin 1(6), 80–83, 1945 | Wilcoxon signed-rank test (Task 7 bonus) |
| J. Demšar, "Statistical Comparisons of Classifiers over Multiple Data Sets", Journal of Machine Learning Research 7, 2006 | Statistical tests over several instances (Task 7 bonus) |

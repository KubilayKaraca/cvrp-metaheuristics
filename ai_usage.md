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

No other AI tools (e.g. ChatGPT, Copilot) have been used so far.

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

## 3. Example prompts

1. "Explain this project description to me completely." (original in Turkish)
2. "In the TSP → CVRP reduction, why do we choose K = 1, and why is choosing a large Q not enough on its own? Explain briefly, do not write text." (original in Turkish)
3. "This is the section we wrote. Do not rewrite it; only list the logical errors, missing steps and missed edge cases." (original in Turkish)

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

**Documents and configuration**

| File | Origin |
|---|---|
| `report/m1/m1.tex` | Written by Claude (AI) – first draft of the Milestone 1 report |
| `README.md` | Written by Claude (AI) |
| `requirements.txt` | Written by Claude (AI) |
| `.gitignore` | Written by Claude (AI) |
| `team.json` | Written by Claude (AI); names and student IDs provided by the team |
| `ai_usage.md` | Written by Claude (AI) from information provided by the team; each member checks their own rows |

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
| 2026-11-28 | Tuana Pektaş | Claude | Feasibility checker | Explanation of the next step, list of topics to learn and a step-by-step plan for the checker and its tests (no code) |
| 2026-11-28 | Tuana Pektaş | Claude | Feasibility checker | Review of our checker and tests (debugging): all tests pass; one issue reported (NumPy integer ids are rejected as invalid). No code changes by Claude |
| 2026-11-28 | Tuana Pektaş | Claude | Feasibility checker | Second review after our fix (NumPy integer ids accepted, bool ids rejected, `src/evaluation.py` adapted to NumPy arrays): all 14 checker tests and the parser tests pass. No code changes by Claude |
| 2026-11-28 | Tuana Pektaş | Claude | README | README section on the feasibility checker, its test command and the project layout updated by Claude |
| 2026-11-28 | Elif Ozan | Claude | Clarke–Wright (Task 3) | Explanation of the next step, list of topics to learn and a step-by-step plan, including a hand-calculated test example with expected routes and costs (no code) |
| 2026-11-28 | Elif Ozan | Claude | Clarke–Wright (Task 3) | Review of our implementation and tests: all tests pass, results match an independent re-check of the same rules. No code changes by Claude |
| 2026-11-28 | Elif Ozan | Claude | Clarke–Wright (Task 3) | Second review after our changes (reference to Clarke & Wright 1964, design decisions and time complexity added as comments): all tests pass. No code changes by Claude |
| 2026-11-28 | Elif Ozan | Claude | README | README section on the Clarke–Wright algorithm, its test command, results table and the project layout updated by Claude |
| 2026-11-28 | Zehra Gebeş | Claude | Tabu Search (Task 5) | Explanation of the next step, list of topics to learn and a step-by-step plan for the neighbourhood moves (relocate, swap, 2-opt, 2-opt*), their delta formulas, the tabu search loop and the tests (no code) |
| 2026-11-29 | Zehra Gebeş | Claude | Tabu Search (Task 5) | Review of the neighbourhood moves, the tabu search, its tests and the M2 demo script: all tests pass; points to improve reported (unused no-improvement counter, missing comments on design decisions, references and complexity, demo not handling a run without a feasible solution). No code changes by Claude |
| 2026-11-29 | Kubilay Karaca | — | Tabu Search (Task 5) | Statement by Kubilay Karaca: the neighbourhood moves (`src/neighborhoods.py`), their tests (`scripts/test_neighborhoods.py`) and the demo script (`scripts/demo_m2.py`) were written by him without any AI tool |
| 2026-11-29 | Zehra Gebeş | — | Tabu Search (Task 5) | Statement by Zehra Gebeş (confirmed via Kubilay Karaca): the tabu search (`src/tabu_search.py`) and its tests (`scripts/test_tabu_search.py`) were written by her without any AI tool |
| 2026-11-29 | Kubilay Karaca | Claude | Tabu Search (Task 5) | Second review after our fixes (design decisions, references and complexity added as comments; max_no_improve stopping rule; demo handles a run without a feasible solution): all tests pass. No code changes by Claude |
| 2026-11-29 | Zehra Gebeş | Claude | README | README section on the tabu search, its test and demo commands, example results and the project layout updated by Claude |
| 2026-12-05 | Kubilay Karaca | Claude | Planning | Division of the remaining work into four parts, order and schedule until the final submission, check of the parts against the deliverables in Section 5 of the description |
| 2026-12-05 | Kubilay Karaca | Claude | Genetic Algorithm and Split (Task 4) | List of topics to learn with suggested sources, and a step-by-step plan for Split, the genetic algorithm and their tests (no code). Claude computed the capacity slack of each instance and suggested a fleet-limited Split with penalised capacity because of the small slack of A-n45-k6 |
| 2026-12-05 | Team | — | Genetic Algorithm and Split (Task 4) | Statement by the team (confirmed via Kubilay Karaca): `src/split.py` (Kubilay Karaca), `scripts/test_split.py` (Tuana Pektaş), `src/genetic_algorithm.py` (Zehra Gebeş) and `scripts/test_genetic_algorithm.py` (Elif Ozan) were written without any AI tool |
| 2026-12-05 | Kubilay Karaca | Claude | Genetic Algorithm and Split (Task 4) | Review of Split, the genetic algorithm and their tests: all tests pass. Points reported: the pure GA does not improve on its Clarke–Wright starting solution on A-n60-k9, A-n80-k10 and the MediDrone instance within 10 s (the memetic GA does); the cost of the memetic local search is missing from the complexity note; the memetic test may fail on slower computers. No code changes by Claude |
| 2026-12-05 | Kubilay Karaca | Claude | Genetic Algorithm and Split (Task 4) | Second review after our fixes (memetic GA named as the configuration for the experiments, complexity of the memetic local search added, memetic test turned into a warning with 20 s for A-n45-k6): all tests pass. One point reported: most of the design-decision notes at the top of `src/genetic_algorithm.py` were removed during the edit. No code changes by Claude |
| 2026-12-05 | Kubilay Karaca | Claude | README | README section on Split and the genetic algorithm, its test commands, example results and the project layout updated by Claude |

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

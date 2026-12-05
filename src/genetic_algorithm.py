# Origin: own code (Zehra Gebeş) — Giant-tour + Split Genetic Algorithm
# adapted from Prins (2004) and Eiben & Smith (2015).
"""
Population-based Genetic Algorithm (with optional Memetic local search) for CVRP.

References:
    - Prins, C. (2004). "A simple and effective evolutionary algorithm for the
      vehicle routing problem." Computers & Operations Research, 31(12),
      1985–2002. (Giant-tour chromosome + Split DP decoding + memetic framework.)
    - Eiben, A. E. & Smith, J. E. (2015). Introduction to Evolutionary Computing,
      2nd ed., Springer. (Binary tournament selection, Order Crossover OX,
      inversion mutation, generational replacement with elitism.)
    The code is entirely our own implementation.

Design decisions (Task 4):
    - Representation: giant tour (tuple permutation of 1..n without depot).
    - Decoding & fitness: K-bounded, penalized-capacity Split DP (src/split.py).
      Fitness is penalized cost = distance + lam * overload; default lam is the
      maximum distance in the distance matrix so 1 unit of overload outweighs
      any single-edge distance saving.
    - Initial population: 1 individual seeded from Clarke–Wright Savings
      (via routes_to_giant_tour), remaining individuals generated as unique
      random permutations (default pop_size = 30).
    - Selection: binary tournament (2 distinct individuals sampled uniformly;
      lower penalized fitness wins).
    - Crossover: Order Crossover (OX) applied with probability pc (default 0.9),
      preserving relative customer order without creating invalid permutations.
    - Mutation: inversion mutation applied with probability pm (default 0.2),
      reversing a random sub-segment (analogous to 2-opt on the giant tour).
    - Replacement & diversity: generational replacement carrying over the top
      `elite` individuals (default 2) and rejecting duplicate giant tours via
      an O(1) tuple set lookup (with an attempt cap to prevent infinite loops).
    - Memetic local search (primary configuration for experiments, memetic=True):
      applies R rounds (ls_rounds) of first-improvement relocate and inter-route
      swap local search on decoded routes (reusing O(1) deltas from
      src/neighborhoods.py) before re-encoding to a giant tour. Pure GA
      (memetic=False, function default) is retained as an ablation/comparison
      baseline, since random initial individuals have much higher cost than the
      Clarke–Wright seed and pure crossover/mutation alone struggles to improve
      on CW on tighter/larger instances (consistent with Prins 2004).
    - Stopping criteria: stops when time_limit, max_generations, or
      max_no_improve is reached; at least one must be provided.

Complexity per generation (P = pop_size, n = customers, K = vehicles, L = max
route length under the 1.5*Q Split cutoff, R = ls_rounds):
    - Selection, OX crossover, and inversion mutation: O(n) per offspring.
    - Duplicate check (tuple hash lookup):             O(1) expected (O(n) hash).
    - K-bounded Split DP evaluation:                   O(K * n * L) per offspring.
    - Pure GA per generation:                          O(P * K * n * L).
    - Local search per offspring (memetic=True):       ~O(n^2) candidate moves
      per round -> O(R * n^2) for R rounds (each delta evaluated in O(1)).
    - Memetic GA per generation:                       O(P * (K * n * L + R * n^2)).
"""

from dataclasses import dataclass
import math
import random
import time

from src.clarke_wright import clarke_wright_savings
from src.evaluation import total_cost
from src.neighborhoods import (
    apply_relocate,
    apply_swap,
    relocate_delta,
    route_overload,
    swap_delta,
)
from src.split import SplitResult, default_lambda, routes_to_giant_tour, split

EPS = 1e-9


@dataclass
class Individual:
    tour: tuple[int, ...]
    split_res: SplitResult

    @property
    def fitness(self):
        return self.split_res.penalized


@dataclass
class GAResult:
    routes: list[list[int]] | None
    cost: float | None
    convergence: list[tuple[float, float]]
    iterations: int
    elapsed_time: float
    evaluations: int

def tournament(population, rng):
    """Binary tournament selection: pick 2 random individuals, return the fitter."""
    if len(population) == 1:
        return population[0]
    a, b = rng.sample(population, 2)
    return a if a.fitness <= b.fitness else b


def order_crossover_with_cuts(p1, p2, cut_a, cut_b):
    """Deterministic OX helper for explicit inclusive cut indices cut_a <= cut_b."""
    n = len(p1)
    child = [None] * n
    segment = p1[cut_a : cut_b + 1]
    child[cut_a : cut_b + 1] = segment
    in_segment = set(segment)


    fill_idx = (cut_b + 1) % n
    for offset in range(n):
        gene = p2[(cut_b + 1 + offset) % n]
        if gene not in in_segment:
            child[fill_idx] = gene
            fill_idx = (fill_idx + 1) % n

    return tuple(child)


def order_crossover(p1, p2, rng):
    """Order Crossover (OX): preserves a slice from p1 and relative order from p2."""
    n = len(p1)
    if n < 2:
        return tuple(p1)
    cut_a, cut_b = sorted(rng.sample(range(n), 2))
    return order_crossover_with_cuts(p1, p2, cut_a, cut_b)


def mutate(tour, rng):
    """Inversion mutation: reverse a random sub-segment of the giant tour."""
    n = len(tour)
    if n < 2:
        return tuple(tour)
    i, j = sorted(rng.sample(range(n), 2))
    tour_tuple = tuple(tour)
    return tour_tuple[:i] + tour_tuple[i : j + 1][::-1] + tour_tuple[j + 1 :]

def memetic_local_search(split_res, instance, dist, lam, max_rounds=2):
    """
    First-improvement local search on decoded routes using O(1) relocate and
    inter-route swap deltas from src/neighborhoods.py. Route count stays <= K.
    Returns an improved giant tour tuple.

    Time complexity:
        - Each round scans O(n^2) candidate relocate/swap moves in O(1) each
          -> O(R * n^2) for R = max_rounds.
    """
    routes = [list(r) for r in split_res.routes]
    Q = instance.Q
    demands = instance.demands
    loads = [sum(demands[c] for c in r) for r in routes]

    for _ in range(max_rounds):
        improved = False
        num_routes = len(routes)

        for r1 in range(num_routes):
            p1 = 0
            while p1 < len(routes[r1]):
                ov1_old = route_overload(loads[r1], Q)
                moved = False

                # Intra-route relocate
                if len(routes[r1]) >= 3:
                    for p2 in range(len(routes[r1])):
                        if p2 == p1:
                            continue
                        dc, _, _ = relocate_delta(routes, loads, r1, p1, r1, p2, dist, demands)
                        if dc < -EPS:
                            apply_relocate(routes, loads, r1, p1, r1, p2, demands)
                            improved = True
                            moved = True
                            break

                if not moved:
                    for r2 in range(num_routes):
                        if r2 == r1:
                            continue
                        ov2_old = route_overload(loads[r2], Q)
                        for p2 in range(len(routes[r2]) + 1):
                            dc, nl1, nl2 = relocate_delta(
                                routes, loads, r1, p1, r2, p2, dist, demands
                            )
                            delta_ov = (
                                route_overload(nl1, Q)
                                + route_overload(nl2, Q)
                                - ov1_old
                                - ov2_old
                            )
                            if dc + lam * delta_ov < -EPS:
                                apply_relocate(routes, loads, r1, p1, r2, p2, demands)
                                improved = True
                                moved = True
                                break
                        if moved:
                            break

                if not moved:
                    p1 += 1

        for r1 in range(num_routes):
            for r2 in range(r1 + 1, num_routes):
                p1 = 0
                while p1 < len(routes[r1]):
                    ov1_old = route_overload(loads[r1], Q)
                    ov2_old = route_overload(loads[r2], Q)
                    swapped = False
                    for p2 in range(len(routes[r2])):
                        dc, nl1, nl2 = swap_delta(
                            routes, loads, r1, p1, r2, p2, dist, demands
                        )
                        delta_ov = (
                            route_overload(nl1, Q)
                            + route_overload(nl2, Q)
                            - ov1_old
                            - ov2_old
                        )
                        if dc + lam * delta_ov < -EPS:
                            apply_swap(routes, loads, r1, p1, r2, p2, demands)
                            improved = True
                            swapped = True
                            break
                    if not swapped:
                        p1 += 1

        if not improved:
            break

    non_empty = [r for r in routes if len(r) > 0]
    return tuple(routes_to_giant_tour(non_empty))

def genetic_algorithm(
    instance,
    dist,
    seed=0,
    time_limit=10.0,
    max_generations=None,
    max_no_improve=None,
    pop_size=30,
    pc=0.9,
    pm=0.2,
    elite=2,
    lam=None,
    memetic=False,
    ls_rounds=2,
):
    """
    Run the Giant-Tour + Split Genetic Algorithm (Pure or Memetic) for CVRP.

    Time complexity per generation (P = pop_size, R = ls_rounds):
        - Pure GA (memetic=False):    O(P * K * n * L)
        - Memetic GA (memetic=True):  O(P * (K * n * L + R * n^2))
    """
    if time_limit is None and max_generations is None and max_no_improve is None:
        raise ValueError(
            "Provide at least one stopping criterion: time_limit, max_generations, or max_no_improve."
        )
    if elite < 0 or elite >= pop_size:
        raise ValueError(f"elite ({elite}) must satisfy 0 <= elite < pop_size ({pop_size}).")

    rng = random.Random(seed)
    start_time = time.perf_counter()

    n = instance.n
    pen_lam = default_lambda(dist) if lam is None else float(lam)

    best_feasible_routes = None
    best_feasible_cost = math.inf
    convergence = []
    eval_count = 0

    def evaluate(tour_tuple):
        nonlocal eval_count, best_feasible_routes, best_feasible_cost
        res = split(tour_tuple, instance, dist, lam=pen_lam)
        eval_count += 1
        if res.overload == 0 and len(res.routes) <= instance.K:
            if res.distance < best_feasible_cost - EPS:
                best_feasible_cost = res.distance
                best_feasible_routes = [list(r) for r in res.routes]
                convergence.append((time.perf_counter() - start_time, best_feasible_cost))
        return Individual(tour=tour_tuple, split_res=res)

    population = []
    seen = set()

    cw_tour = tuple(routes_to_giant_tour(clarke_wright_savings(instance, dist)))
    seen.add(cw_tour)
    cw_ind = evaluate(cw_tour)
    if memetic:
        ls_tour = memetic_local_search(cw_ind.split_res, instance, dist, pen_lam, max_rounds=ls_rounds)
        if ls_tour != cw_tour:
            ls_ind = evaluate(ls_tour)
            if ls_ind.fitness < cw_ind.fitness - EPS:
                seen.add(ls_tour)
                cw_ind = ls_ind
    population.append(cw_ind)

    base_customers = list(range(1, n + 1))
    init_attempts = 0
    max_init_attempts = pop_size * 20

    while len(population) < pop_size:
        init_attempts += 1
        perm = list(base_customers)
        rng.shuffle(perm)
        tour_tuple = tuple(perm)
        if tour_tuple in seen and init_attempts < max_init_attempts:
            continue
        seen.add(tour_tuple)
        population.append(evaluate(tour_tuple))

    # Stage 7: Generational main loop
    generations = 0
    no_improve_gens = 0

    while True:
        if max_generations is not None and generations >= max_generations:
            break
        if max_no_improve is not None and no_improve_gens >= max_no_improve:
            break
        if time_limit is not None and (time.perf_counter() - start_time) >= time_limit:
            break

        generations += 1
        prev_best_cost = best_feasible_cost

        population.sort(key=lambda ind: ind.fitness)
        next_pop = list(population[:elite])
        next_seen = {ind.tour for ind in next_pop}

        attempts = 0
        max_attempts = pop_size * 20

        while len(next_pop) < pop_size:
            if time_limit is not None and (time.perf_counter() - start_time) >= time_limit:
                break

            attempts += 1
            parent1 = tournament(population, rng)
            parent2 = tournament(population, rng)

            if rng.random() < pc:
                child_tour = order_crossover(parent1.tour, parent2.tour, rng)
            else:
                child_tour = parent1.tour

            if rng.random() < pm:
                child_tour = mutate(child_tour, rng)

            if child_tour in next_seen and attempts < max_attempts:
                continue

            child_ind = evaluate(child_tour)

            # Stage 9 (Optional memetic local search)
            if memetic:
                ls_tour = memetic_local_search(
                    child_ind.split_res, instance, dist, pen_lam, max_rounds=ls_rounds
                )
                if ls_tour != child_tour:
                    if ls_tour not in next_seen or attempts >= max_attempts:
                        ls_ind = evaluate(ls_tour)
                        if ls_ind.fitness < child_ind.fitness - EPS:
                            child_ind = ls_ind

            if child_ind.tour in next_seen and attempts < max_attempts:
                continue

            next_seen.add(child_ind.tour)
            next_pop.append(child_ind)

        # If time expired mid-generation, stop without corrupting population size
        if len(next_pop) < pop_size:
            break

        population = next_pop

        if best_feasible_cost < prev_best_cost - EPS:
            no_improve_gens = 0
        else:
            no_improve_gens += 1

    elapsed_time = time.perf_counter() - start_time
    if best_feasible_routes is None:
        return GAResult(
            routes=None,
            cost=None,
            convergence=convergence,
            iterations=generations,
            elapsed_time=elapsed_time,
            evaluations=eval_count,
        )

    cleaned_routes = [r for r in best_feasible_routes if len(r) > 0]
    exact_cost = float(total_cost(cleaned_routes, dist))
    return GAResult(
        routes=cleaned_routes,
        cost=exact_cost,
        convergence=convergence,
        iterations=generations,
        elapsed_time=elapsed_time,
        evaluations=eval_count,
    )
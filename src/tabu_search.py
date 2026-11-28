# Origin: own code (Zehra Gebeş) — Tabu Search metaheuristic for CVRP
# adapted from Glover (1989), Gendreau et al. (1994), and Potvin & Rousseau (1995).
"""
Trajectory-based Tabu Search metaheuristic for CVRP with adaptive penalties.

References:
    - Glover, F. (1989). "Tabu Search—Part I." ORSA Journal on Computing,
      1(3), 190–206. (Core tabu search framework and aspiration logic.)
    - Glover, F. & Laguna, M. (1997). Tabu Search. Kluwer Academic Publishers.
    - Gendreau, M., Hertz, A., & Laporte, G. (1994). "A Tabu Search Heuristic
      for the Vehicle Routing Problem." Management Science, 40(10), 1276–1290.
      (Adaptive penalty strategy for infeasible solutions.)
    - Potvin, J.-Y. & Rousseau, J.-M. (1995). "An Exchange Heuristic for
      Routeing Problems with Time Windows." Journal of the Operational Research
      Society, 46(12), 1433–1446. (2-opt* inter-route tail-exchange operator.)
    The code is entirely our own implementation.

Design decisions (Task 5):
    - Initial solution: deterministic parallel Clarke–Wright Savings.
    - Tabu list structure: stores (customer, route) pairs mapping each moved
      customer and its previous route index to the expiration iteration. Empty
      routes remain as [] during search so route indices stay stable.
    - Tabu tenure: drawn uniformly at random from [tenure_min, tenure_max]
      (default: 7–12 iterations) upon each move.
    - Aspiration criterion: a tabu move is overridden if and only if it yields
      a feasible solution (zero overload and at most K active routes) with a
      strictly lower true cost than the best feasible solution found so far.
    - Capacity and fleet-size handling: infeasible moves are allowed using an
      adaptive penalized objective f = cost + lam * overload + mu * max(0,
      non_empty_routes - K), where lam (capacity) and mu (route count K) are
      multiplied/divided by penalty_factor each iteration within fixed bounds.
    - 2-opt policy: applied only when strictly improving (delta < 0) and is
      not placed on or restricted by the tabu list (routes do not change).
    - 2-opt* tabu check: checks tabu status only for the first customer of
      each exchanged tail (y1 moving to r2, y2 moving to r1) for O(1) lookup,
      while recording all relocated tail customers in the tabu dictionary once
      a 2-opt* move is applied.
    - Stopping criteria: stops when time_limit, max_iterations, or
      max_no_improve (optional non-improving iteration limit) is reached.

Complexity summary:
    - O(n^2) candidate moves per iteration, each evaluated in O(1) via delta
      formulas -> O(n^2) per iteration (versus O(n^3) with full re-evaluation).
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
    apply_two_opt,
    apply_two_opt_star,
    prefix_loads,
    relocate_delta,
    route_overload,
    swap_delta,
    two_opt_delta,
    two_opt_star_delta,
)

EPS = 1e-9


@dataclass
class TabuSearchResult:
    routes: list[list[int]] | None
    cost: float | None
    convergence: list[tuple[float, float]]
    iterations: int
    elapsed_time: float


def tabu_search(
    instance,
    dist,
    seed=0,
    time_limit=10.0,
    max_iterations=None,
    max_no_improve=None,
    tenure_min=7,
    tenure_max=12,
    lambda_init=10.0,
    mu_init=100.0,
    penalty_factor=1.1,
    lambda_min=0.1,
    lambda_max=1e5,
    mu_min=1.0,
    mu_max=1e5,
    use_two_opt_star=True,
    drift_check_interval=200,
):
    """
    Run Tabu Search starting from Clarke–Wright Savings.

    Time complexity per iteration (n = number of customers):
        - Candidate moves (relocate, swap, 2-opt, 2-opt*): O(n^2)
        - Delta evaluation per move:                       O(1)
        - Total per iteration:                             O(n^2)
          (Without O(1) delta evaluation, each iteration would take O(n^3).)
    """
    if time_limit is None and max_iterations is None and max_no_improve is None:
        raise ValueError(
            "Provide at least one stopping criterion: time_limit, max_iterations, or max_no_improve."
        )

    rng = random.Random(seed)
    start_time = time.perf_counter()

    Q = instance.Q
    K = instance.K
    demands = instance.demands

    routes = [list(r) for r in clarke_wright_savings(instance, dist)]
    loads = [sum(demands[c] for c in r) for r in routes]
    current_cost = float(total_cost(routes, dist))
    total_overload = sum(route_overload(ld, Q) for ld in loads)
    non_empty_routes = sum(1 for r in routes if len(r) > 0)

    convergence = []
    if total_overload == 0 and non_empty_routes <= K:
        best_feasible_routes = [list(r) for r in routes]
        best_feasible_cost = current_cost
        convergence.append((time.perf_counter() - start_time, best_feasible_cost))
    else:
        best_feasible_routes = None
        best_feasible_cost = math.inf

    tabu = {}  
    lam = float(lambda_init)
    mu = float(mu_init)
    no_improve_iters = 0
    iteration = 0
    num_routes = len(routes)

    while True:
        if max_iterations is not None and iteration >= max_iterations:
            break
        if max_no_improve is not None and no_improve_iters >= max_no_improve:
            break
        if time_limit is not None and (time.perf_counter() - start_time) >= time_limit:
            break

        iteration += 1
        cur_route_excess = non_empty_routes - K if non_empty_routes > K else 0

        best_move = None
        best_delta_f = math.inf
        tie_count = 0

        best_tabu_move = None
        best_tabu_delta_f = math.inf
        tabu_tie_count = 0

        def consider(move, delta_cost, new_overload, new_non_empty, is_tabu):
            nonlocal best_move, best_delta_f, tie_count
            nonlocal best_tabu_move, best_tabu_delta_f, tabu_tie_count

            new_route_excess = new_non_empty - K if new_non_empty > K else 0
            delta_f = (
                delta_cost
                + lam * (new_overload - total_overload)
                + mu * (new_route_excess - cur_route_excess)
            )

            cand_feasible = (new_overload == 0) and (new_non_empty <= K)
            aspirated = cand_feasible and (current_cost + delta_cost < best_feasible_cost - EPS)

            if not is_tabu or aspirated:
                if delta_f < best_delta_f - EPS:
                    best_delta_f = delta_f
                    best_move = move
                    tie_count = 1
                elif abs(delta_f - best_delta_f) <= EPS:
                    tie_count += 1
                    if rng.randrange(tie_count) == 0:
                        best_move = move
            else:
                if delta_f < best_tabu_delta_f - EPS:
                    best_tabu_delta_f = delta_f
                    best_tabu_move = move
                    tabu_tie_count = 1
                elif abs(delta_f - best_tabu_delta_f) <= EPS:
                    tabu_tie_count += 1
                    if rng.randrange(tabu_tie_count) == 0:
                        best_tabu_move = move

        first_empty_route = next((r for r in range(num_routes) if len(routes[r]) == 0), None)

        for r1 in range(num_routes):
            route1 = routes[r1]
            len1 = len(route1)
            if len1 == 0:
                continue
            ov1_old = route_overload(loads[r1], Q)

            for p1 in range(len1):
                u = route1[p1]

                if len1 >= 3:
                    is_tabu_intra = tabu.get((u, r1), 0) > iteration
                    for p2 in range(len1):
                        if p2 == p1:
                            continue
                        dc, _, _ = relocate_delta(routes, loads, r1, p1, r1, p2, dist, demands)
                        consider(("relocate", r1, p1, r1, p2, dc), dc, total_overload, non_empty_routes, is_tabu_intra)

                for r2 in range(num_routes):
                    if r2 == r1:
                        continue
                    len2 = len(routes[r2])
                    if len2 == 0:
                        if r2 != first_empty_route or len1 == 1:
                            continue

                    ov2_old = route_overload(loads[r2], Q)
                    is_tabu_inter = tabu.get((u, r2), 0) > iteration

                    delta_ne = 0
                    if len1 == 1:
                        delta_ne -= 1
                    if len2 == 0:
                        delta_ne += 1
                    new_ne = non_empty_routes + delta_ne

                    for p2 in range(len2 + 1):
                        dc, nl1, nl2 = relocate_delta(routes, loads, r1, p1, r2, p2, dist, demands)
                        new_ov = (
                            total_overload
                            - ov1_old
                            - ov2_old
                            + route_overload(nl1, Q)
                            + route_overload(nl2, Q)
                        )
                        consider(("relocate", r1, p1, r2, p2, dc), dc, new_ov, new_ne, is_tabu_inter)

        for r1 in range(num_routes):
            route1 = routes[r1]
            len1 = len(route1)
            if len1 == 0:
                continue
            ov1_old = route_overload(loads[r1], Q)

            for r2 in range(r1 + 1, num_routes):
                route2 = routes[r2]
                len2 = len(route2)
                if len2 == 0:
                    continue
                ov2_old = route_overload(loads[r2], Q)

                for p1 in range(len1):
                    u = route1[p1]
                    tabu_u = tabu.get((u, r2), 0) > iteration
                    for p2 in range(len2):
                        v = route2[p2]
                        is_tabu = tabu_u or (tabu.get((v, r1), 0) > iteration)
                        dc, nl1, nl2 = swap_delta(routes, loads, r1, p1, r2, p2, dist, demands)
                        new_ov = (
                            total_overload
                            - ov1_old
                            - ov2_old
                            + route_overload(nl1, Q)
                            + route_overload(nl2, Q)
                        )
                        consider(("swap", r1, p1, r2, p2, dc), dc, new_ov, non_empty_routes, is_tabu)

        for r in range(num_routes):
            route = routes[r]
            length = len(route)
            if length < 3:
                continue
            for i in range(length - 1):
                for j in range(i + 1, length):
                    if i == 0 and j == length - 1:
                        continue
                    dc = two_opt_delta(routes, r, i, j, dist)
                    if dc < -EPS:
                        consider(("2opt", r, i, j, dc), dc, total_overload, non_empty_routes, False)

        if use_two_opt_star:
            prefs = [prefix_loads(r, demands) for r in routes]
            for r1 in range(num_routes):
                len1 = len(routes[r1])
                if len1 == 0:
                    continue
                ov1_old = route_overload(loads[r1], Q)

                for r2 in range(r1 + 1, num_routes):
                    len2 = len(routes[r2])
                    if len2 == 0:
                        continue
                    ov2_old = route_overload(loads[r2], Q)

                    for p1 in range(len1 + 1):
                        y1 = 0 if p1 == len1 else routes[r1][p1]
                        tabu_y1 = (y1 != 0) and (tabu.get((y1, r2), 0) > iteration)

                        for p2 in range(len2 + 1):
                            if (p1 == 0 and p2 == 0) or (p1 == len1 and p2 == len2):
                                continue
                            y2 = 0 if p2 == len2 else routes[r2][p2]
                            is_tabu = tabu_y1 or (
                                (y2 != 0) and (tabu.get((y2, r1), 0) > iteration)
                            )

                            dc, nl1, nl2 = two_opt_star_delta(
                                routes, loads, r1, p1, r2, p2, prefs[r1], prefs[r2], dist
                            )
                            new_ov = (
                                total_overload
                                - ov1_old
                                - ov2_old
                                + route_overload(nl1, Q)
                                + route_overload(nl2, Q)
                            )
                            new_len1 = p1 + (len2 - p2)
                            new_len2 = p2 + (len1 - p1)
                            new_ne = non_empty_routes - 2 + (1 if new_len1 > 0 else 0) + (1 if new_len2 > 0 else 0)
                            consider(("2opt*", r1, p1, r2, p2, dc), dc, new_ov, new_ne, is_tabu)

        chosen = best_move if best_move is not None else best_tabu_move
        if chosen is None:
            break

        move_type = chosen[0]
        if move_type == "relocate":
            _, r1, p1, r2, p2, dc = chosen
            u = routes[r1][p1]
            old_ov = route_overload(loads[r1], Q) + (0 if r1 == r2 else route_overload(loads[r2], Q))
            old_ne_pair = (1 if len(routes[r1]) > 0 else 0) + (0 if r1 == r2 else (1 if len(routes[r2]) > 0 else 0))

            apply_relocate(routes, loads, r1, p1, r2, p2, demands)
            current_cost += dc

            new_ov = route_overload(loads[r1], Q) + (0 if r1 == r2 else route_overload(loads[r2], Q))
            new_ne_pair = (1 if len(routes[r1]) > 0 else 0) + (0 if r1 == r2 else (1 if len(routes[r2]) > 0 else 0))
            total_overload += new_ov - old_ov
            non_empty_routes += new_ne_pair - old_ne_pair

            tabu[(u, r1)] = iteration + rng.randint(tenure_min, tenure_max)

        elif move_type == "swap":
            _, r1, p1, r2, p2, dc = chosen
            u = routes[r1][p1]
            v = routes[r2][p2]
            old_ov = route_overload(loads[r1], Q) + route_overload(loads[r2], Q)

            apply_swap(routes, loads, r1, p1, r2, p2, demands)
            current_cost += dc

            new_ov = route_overload(loads[r1], Q) + route_overload(loads[r2], Q)
            total_overload += new_ov - old_ov

            tabu[(u, r1)] = iteration + rng.randint(tenure_min, tenure_max)
            tabu[(v, r2)] = iteration + rng.randint(tenure_min, tenure_max)

        elif move_type == "2opt":
            _, r, i, j, dc = chosen
            apply_two_opt(routes, r, i, j)
            current_cost += dc

        elif move_type == "2opt*":
            _, r1, p1, r2, p2, dc = chosen
            moved_from_r1 = routes[r1][p1:]
            moved_from_r2 = routes[r2][p2:]
            old_ov = route_overload(loads[r1], Q) + route_overload(loads[r2], Q)
            old_ne_pair = (1 if len(routes[r1]) > 0 else 0) + (1 if len(routes[r2]) > 0 else 0)

            apply_two_opt_star(routes, loads, r1, p1, r2, p2, demands)
            current_cost += dc

            new_ov = route_overload(loads[r1], Q) + route_overload(loads[r2], Q)
            new_ne_pair = (1 if len(routes[r1]) > 0 else 0) + (1 if len(routes[r2]) > 0 else 0)
            total_overload += new_ov - old_ov
            non_empty_routes += new_ne_pair - old_ne_pair

            for c in moved_from_r1:
                tabu[(c, r1)] = iteration + rng.randint(tenure_min, tenure_max)
            for c in moved_from_r2:
                tabu[(c, r2)] = iteration + rng.randint(tenure_min, tenure_max)

        if drift_check_interval and iteration % drift_check_interval == 0:
            recomputed = float(total_cost(routes, dist))
            assert math.isclose(current_cost, recomputed, rel_tol=1e-6, abs_tol=1e-4), (
                f"Cost drift detected at iter {iteration}: {current_cost} vs {recomputed}"
            )
            current_cost = recomputed

        if total_overload == 0 and non_empty_routes <= K:
            if current_cost < best_feasible_cost - EPS:
                best_feasible_cost = current_cost
                best_feasible_routes = [list(r) for r in routes]
                convergence.append((time.perf_counter() - start_time, best_feasible_cost))
                no_improve_iters = 0
            else:
                no_improve_iters += 1
        else:
            no_improve_iters += 1

        if total_overload > 0:
            lam = min(lambda_max, lam * penalty_factor)
        else:
            lam = max(lambda_min, lam / penalty_factor)

        if non_empty_routes > K:
            mu = min(mu_max, mu * penalty_factor)
        else:
            mu = max(mu_min, mu / penalty_factor)

    elapsed_time = time.perf_counter() - start_time
    if best_feasible_routes is None:
        return TabuSearchResult(
            routes=None,
            cost=None,
            convergence=convergence,
            iterations=iteration,
            elapsed_time=elapsed_time,
        )

    cleaned_routes = [r for r in best_feasible_routes if len(r) > 0]
    exact_cost = float(total_cost(cleaned_routes, dist))
    return TabuSearchResult(
        routes=cleaned_routes,
        cost=exact_cost,
        convergence=convergence,
        iterations=iteration,
        elapsed_time=elapsed_time,
    )
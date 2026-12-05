# Origin: own code (Kubilay Karaca) — Split DP adapted from Prins (2004),
# Computers & Operations Research 31(12), 1985–2002.
"""
Giant-tour conversion and Split Dynamic Programming decoders for CVRP.

Reference:
    Prins, C. (2004). "A simple and effective evolutionary algorithm for the
    vehicle routing problem." Computers & Operations Research, 31(12),
    1985–2002.
    The code is entirely our own implementation; the DAG shortest-path Split
    formulation is adapted from Prins (2004).

Design decisions:
    - split_basic: classical exact-capacity, unlimited-fleet Split DP
      (O(n * L) time, where L is the maximum number of customers per route).
    - split: K-bounded, penalized-capacity Split DP tailored for tight fleet
      instances (e.g., A-n45-k6 where total slack K*Q - sum(q) is only 7).
      Route count never exceeds K; capacity overload is penalized as
      c(i, j) = route_dist(i, j) + lam * max(0, load - Q), with inner-loop
      cutoff at load > 1.5 * Q to bound L.
    - Default lambda: maximum distance in the distance matrix, ensuring that
      even 1 unit of overload costs at least as much as any single edge saving.
"""

from dataclasses import dataclass
import math


EPS = 1e-12


@dataclass
class SplitResult:
    routes: list[list[int]]
    distance: float
    overload: int
    penalized: float


def routes_to_giant_tour(routes):
    """Concatenate routes in order into a single giant tour (list of customer IDs)."""
    return [cid for route in routes for cid in route]


def default_lambda(dist):
    """Return the maximum distance in the matrix as the default overload penalty."""
    if not dist:
        return 1.0
    return float(max(max(row) for row in dist))


def split_basic(tour, instance, dist):
    """
    Classical Prins (2004) Split DP (unlimited vehicles, hard capacity Q).

    DAG formulation:
        - Nodes: positions 0, 1, ..., n along the giant tour.
        - Arc (i, j) with i < j exists iff load(tour[i:j]) <= Q, with cost
          equal to route distance 0 -> tour[i] -> ... -> tour[j-1] -> 0.
        - Recurrence: V[0] = 0; V[j] = min_{i < j} (V[i] + dist_route(i, j)).

    Time complexity:
        - Worst case: O(n^2).
        - Typical: O(n * L) where L is the maximum number of customers that
          fit within capacity Q, thanks to early break when load > Q.
    """
    n = len(tour)
    if n == 0:
        return SplitResult(routes=[], distance=0.0, overload=0, penalized=0.0)

    Q = instance.Q
    demands = instance.demands

    V = [math.inf] * (n + 1)
    pred = [-1] * (n + 1)
    V[0] = 0.0

    for i in range(n):
        base = V[i]
        if math.isinf(base):
            continue

        load = 0
        inner_dist = 0.0
        first = tour[i]
        prev = first

        for j in range(i + 1, n + 1):
            curr = tour[j - 1]
            load += demands[curr]
            if load > Q:
                break

            if j > i + 1:
                inner_dist += dist[prev][curr]
            prev = curr

            route_dist = dist[0][first] + inner_dist + dist[curr][0]
            cand = base + route_dist
            if cand < V[j] - EPS:
                V[j] = cand
                pred[j] = i

    if math.isinf(V[n]):
        raise ValueError("split_basic could not decode tour (check q_i <= Q).")

    routes = []
    j = n
    while j > 0:
        i = pred[j]
        routes.append(list(tour[i:j]))
        j = i
    routes.reverse()

    return SplitResult(
        routes=routes,
        distance=float(V[n]),
        overload=0,
        penalized=float(V[n]),
    )


def _split_k_bounded_core(tour, instance, dist, lam, max_load):
    """Internal layered DP for K-bounded penalized Split with load cutoff."""
    n = len(tour)
    K = min(instance.K, n)
    Q = instance.Q
    demands = instance.demands

    arcs = [[] for _ in range(n)]
    for i in range(n):
        load = 0
        inner_dist = 0.0
        first = tour[i]
        prev = first
        row_arcs = arcs[i]

        for j in range(i + 1, n + 1):
            curr = tour[j - 1]
            load += demands[curr]
            if load > max_load and j > i + 1:
                break

            if j > i + 1:
                inner_dist += dist[prev][curr]
            prev = curr

            route_dist = dist[0][first] + inner_dist + dist[curr][0]
            ov = load - Q if load > Q else 0
            penalized_arc = route_dist + lam * ov
            row_arcs.append((j, penalized_arc, route_dist, ov))

    V = [[math.inf] * (n + 1) for _ in range(K + 1)]
    pred = [[-1] * (n + 1) for _ in range(K + 1)]
    V[0][0] = 0.0

    for k in range(1, K + 1):
        prev_v = V[k - 1]
        curr_v = V[k]
        curr_pred = pred[k]

        for i in range(k - 1, n):
            base = prev_v[i]
            if math.isinf(base):
                continue
            for j, pen_cost, _, _ in arcs[i]:
                cand = base + pen_cost
                if cand < curr_v[j] - EPS:
                    curr_v[j] = cand
                    curr_pred[j] = i

    best_k = None
    best_pen = math.inf
    for k in range(1, K + 1):
        if V[k][n] < best_pen - EPS:
            best_pen = V[k][n]
            best_k = k

    if best_k is None:
        return None

    routes = []
    j = n
    k = best_k
    while k > 0:
        i = pred[k][j]
        routes.append(list(tour[i:j]))
        j = i
        k -= 1
    routes.reverse()

    total_dist = 0.0
    total_ov = 0
    for route in routes:
        r_dist = dist[0][route[0]]
        r_load = demands[route[0]]
        for idx in range(len(route) - 1):
            r_dist += dist[route[idx]][route[idx + 1]]
            r_load += demands[route[idx + 1]]
        r_dist += dist[route[-1]][0]
        total_dist += r_dist
        if r_load > Q:
            total_ov += r_load - Q

    return SplitResult(
        routes=routes,
        distance=float(total_dist),
        overload=int(total_ov),
        penalized=float(total_dist + lam * total_ov),
    )


def split(tour, instance, dist, lam=None):
    """
    K-bounded, penalized-capacity Split DP for the Genetic Algorithm.

    Recurrence:
        V[k][j] = min_{i < j} (V[k-1][i] + c(i, j)),  for k = 1..K,
        where c(i, j) = route_dist(i, j) + lam * max(0, load(i, j) - Q).
        Inner loop stops when load > 1.5 * Q (falls back to unbounded load
        only if no K-route partition exists within 1.5 * Q).

    Time complexity:
        - O(K * n * L), where L is the max route length under the 1.5 * Q cutoff.
    """
    n = len(tour)
    if n == 0:
        return SplitResult(routes=[], distance=0.0, overload=0, penalized=0.0)

    if lam is None:
        lam = default_lambda(dist)

    res = _split_k_bounded_core(tour, instance, dist, float(lam), 1.5 * instance.Q)
    if res is None:
        # Defensive fallback for extreme synthetic instances
        res = _split_k_bounded_core(tour, instance, dist, float(lam), math.inf)
    return res
# Origin: own code (Kubilay Karaca) — implementation of the parallel savings
# algorithm adapted from Clarke & Wright (1964), Operations Research 12(4), 568–581.
"""
Parallel Clarke–Wright Savings Algorithm for CVRP.

Reference:
    Clarke, G. & Wright, J. W. (1964). "Scheduling of vehicles from a central
    depot to a number of delivery points." Operations Research, 12(4), 568–581.
    The code is entirely our own implementation; the algorithmic logic is
    adapted from the paper above.

Design decisions:
    - Parallel version: all customers start in individual routes and routes
      are merged concurrently in order of decreasing savings.
    - Positive savings only: only merges with s(i, j) > 0 are performed.
    - Deterministic tie-breaking: equal savings are ordered by increasing i,
      then increasing j.
    - Fleet size K is not enforced: only the capacity constraint Q is checked
      during merges. As a result, some instances (e.g., A-n45-k6 with 7 routes
      vs. K = 6) may exceed K routes.
"""

from itertools import combinations


def clarke_wright_savings(instance, dist):
    """
    Time complexity (where n is the number of customers):
    - Pair generation and savings calculation: O(n^2)
    - Sorting the savings list:                O(n^2 log n)
    - Merge loop:                              O(n^2)
    - Overall:                                 O(n^2 log n)
    """
    n = instance.n
    Q = instance.Q
    demands = instance.demands

    routes = {i: [i] for i in range(1, n + 1)}
    route_of = {i: i for i in range(1, n + 1)}
    load = {i: demands[i] for i in range(1, n + 1)}

    savings = []
    for i, j in combinations(range(1, n + 1), 2):
        s = dist[0][i] + dist[0][j] - dist[i][j]
        savings.append((s, i, j))

    savings.sort(key=lambda item: (-item[0], item[1], item[2]))

    for s, i, j in savings:
        if s <= 0:
            break

        ri = route_of[i]
        rj = route_of[j]
        if ri == rj:
            continue

        if load[ri] + load[rj] > Q:
            continue

        route_a = routes[ri]
        route_b = routes[rj]
        if (i != route_a[0] and i != route_a[-1]) or (
            j != route_b[0] and j != route_b[-1]
        ):
            continue

        if route_a[-1] != i:
            route_a = route_a[::-1]
        if route_b[0] != j:
            route_b = route_b[::-1]

        routes[ri] = route_a + route_b
        load[ri] += load[rj]

        for customer in route_b:
            route_of[customer] = ri

        del routes[rj]
        del load[rj]

    return list(routes.values())
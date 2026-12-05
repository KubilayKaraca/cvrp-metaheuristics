# Origin: own code (Kubilay Karaca) — exact CVRP solver using Held–Karp
# dynamic programming (Held & Karp, 1962) and subset set-partitioning DP.
"""
Exact CVRP solver for small instances (n <= 12).

Reference:
    Held, M. & Karp, R. M. (1962). "A dynamic programming approach to
    sequencing problems." Journal of the Society for Industrial and Applied
    Mathematics (SIAM), 10(1), 196–210.
    The code is entirely our own implementation.

Method:
    1. Subset loads: compute total demand for every customer bitmask in O(2^n)
       by stripping the lowest set bit.
    2. Single-route Held–Karp DP: for every capacity-feasible subset mask
       (load <= Q), compute the shortest depot-to-depot route visiting exactly
       the customers in mask.
    3. Set-partitioning DP: best[k][mask] = minimum cost to partition mask
       into exactly k non-empty feasible routes. To avoid counting the same
       partition multiple times, only submasks containing the lowest set bit
       of mask are tried as the new route.

Time complexity:
    - Subset loads:           O(2^n)
    - Held–Karp DP:           O(2^n * n^2)
    - Set-partitioning DP:    O(K * 3^n)
    - Overall:                O(2^n * n^2) + O(K * 3^n)

Guard:
    Raises ValueError if n > 12 due to exponential time and memory growth.
"""

from dataclasses import dataclass
import math

from src.evaluation import total_cost

EPS = 1e-12
MAX_EXACT_N = 12


@dataclass
class ExactResult:
    routes: list[list[int]]
    cost: float


def solve_exact(instance, dist):
    """
    Solve CVRP to proven optimality using Held–Karp + set-partitioning DP.

    Time complexity: O(2^n * n^2) + O(K * 3^n).
    """
    n = instance.n
    if n > MAX_EXACT_N:
        raise ValueError(
            f"Exact solver is limited to n <= {MAX_EXACT_N} (got n = {n})."
        )
    if n == 0:
        return ExactResult(routes=[], cost=0.0)

    Q = instance.Q
    K = min(instance.K, n)
    demands = instance.demands

    customers = list(range(1, n + 1))
    for cid in customers:
        if demands[cid] > Q:
            raise ValueError(
                f"Customer {cid} demand ({demands[cid]}) exceeds capacity Q ({Q})."
            )

    num_masks = 1 << n
    full_mask = num_masks - 1

    subset_load = [0] * num_masks
    for mask in range(1, num_masks):
        lsb = mask & -mask
        bit = lsb.bit_length() - 1
        subset_load[mask] = subset_load[mask ^ lsb] + demands[customers[bit]]

    dp = [[math.inf] * n for _ in range(num_masks)]
    parent = [[-1] * n for _ in range(num_masks)]

    for i in range(n):
        single = 1 << i
        dp[single][i] = float(dist[0][customers[i]])

    for mask in range(1, num_masks):
        if subset_load[mask] > Q:
            continue

        row = dp[mask]
        rem_set = mask
        while rem_set:
            lsb_i = rem_set & -rem_set
            i = lsb_i.bit_length() - 1
            rem_set ^= lsb_i

            cur_cost = row[i]
            if math.isinf(cur_cost):
                continue
            ci = customers[i]

            avail = full_mask ^ mask
            while avail:
                lsb_j = avail & -avail
                j = lsb_j.bit_length() - 1
                avail ^= lsb_j

                next_mask = mask | lsb_j
                if subset_load[next_mask] > Q:
                    continue

                cand = cur_cost + dist[ci][customers[j]]
                if cand < dp[next_mask][j] - EPS:
                    dp[next_mask][j] = cand
                    parent[next_mask][j] = i

    route_cost = [math.inf] * num_masks
    route_end = [-1] * num_masks

    for mask in range(1, num_masks):
        if subset_load[mask] > Q:
            continue
        best_c = math.inf
        best_last = -1
        rem_set = mask
        while rem_set:
            lsb_i = rem_set & -rem_set
            i = lsb_i.bit_length() - 1
            rem_set ^= lsb_i

            cand = dp[mask][i] + dist[customers[i]][0]
            if cand < best_c - EPS:
                best_c = cand
                best_last = i
        route_cost[mask] = best_c
        route_end[mask] = best_last

    best = [[math.inf] * num_masks for _ in range(K + 1)]
    choice = [[0] * num_masks for _ in range(K + 1)]
    best[0][0] = 0.0

    for mask in range(1, num_masks):
        if not math.isinf(route_cost[mask]):
            best[1][mask] = route_cost[mask]
            choice[1][mask] = mask

    for k in range(2, K + 1):
        prev_best = best[k - 1]
        curr_best = best[k]
        curr_choice = choice[k]

        for mask in range(1, num_masks):
            if mask.bit_count() < k:
                continue

            lsb = mask & -mask
            rest = mask ^ lsb

            best_val = math.inf
            best_sub = 0
            s = (rest - 1) & rest
            while True:
                sub = s | lsb
                rc = route_cost[sub]
                if not math.isinf(rc):
                    rem = rest ^ s
                    pc = prev_best[rem]
                    if not math.isinf(pc):
                        cand = rc + pc
                        if cand < best_val - EPS:
                            best_val = cand
                            best_sub = sub
                if s == 0:
                    break
                s = (s - 1) & rest

            curr_best[mask] = best_val
            curr_choice[mask] = best_sub

    best_k = None
    best_total = math.inf
    for k in range(1, K + 1):
        if best[k][full_mask] < best_total - EPS:
            best_total = best[k][full_mask]
            best_k = k

    if best_k is None:
        raise ValueError(
            f"No feasible solution exists with K={instance.K} vehicles and Q={Q}."
        )

    route_masks = []
    cur_mask = full_mask
    k = best_k
    while k > 0:
        sub = choice[k][cur_mask]
        route_masks.append(sub)
        cur_mask ^= sub
        k -= 1

    routes = []
    for sub in route_masks:
        order = []
        end = route_end[sub]
        m = sub
        while end != -1:
            order.append(customers[end])
            prev_bit = parent[m][end]
            m ^= 1 << end
            end = prev_bit
        order.reverse()
        routes.append(order)

    routes.sort(key=lambda r: r[0])
    exact_cost = float(total_cost(routes, dist))
    return ExactResult(routes=routes, cost=exact_cost)
# Origin: own code (Kubilay Karaca)

def route_overload(load, Q):
    return load - Q if load > Q else 0


def node_neighbors(route, pos):
    prev_node = 0 if pos == 0 else route[pos - 1]
    next_node = 0 if pos == len(route) - 1 else route[pos + 1]
    return prev_node, next_node


def prefix_loads(route, demands):
    pref = [0] * (len(route) + 1)
    running = 0
    for idx, cid in enumerate(route):
        running += demands[cid]
        pref[idx + 1] = running
    return pref


def relocate_delta(routes, loads, r1, p1, r2, p2, dist, demands):
    route1 = routes[r1]
    u = route1[p1]
    a, b = node_neighbors(route1, p1)
    delta_remove = dist[a][b] - dist[a][u] - dist[u][b]

    if r1 == r2:
        if p2 == p1:
            return 0.0, loads[r1], loads[r1]
        reduced_len = len(route1) - 1
        if p2 == 0:
            c = 0
        else:
            c_idx = p2 - 1 if (p2 - 1) < p1 else p2
            c = route1[c_idx]
        if p2 == reduced_len:
            e = 0
        else:
            e_idx = p2 if p2 < p1 else p2 + 1
            e = route1[e_idx]
        delta_insert = dist[c][u] + dist[u][e] - dist[c][e]
        return delta_remove + delta_insert, loads[r1], loads[r1]

    route2 = routes[r2]
    c = 0 if p2 == 0 else route2[p2 - 1]
    e = 0 if p2 == len(route2) else route2[p2]
    delta_insert = dist[c][u] + dist[u][e] - dist[c][e]

    q_u = demands[u]
    return delta_remove + delta_insert, loads[r1] - q_u, loads[r2] + q_u


def apply_relocate(routes, loads, r1, p1, r2, p2, demands):
    u = routes[r1].pop(p1)
    routes[r2].insert(p2, u)
    if r1 != r2:
        q_u = demands[u]
        loads[r1] -= q_u
        loads[r2] += q_u


def swap_delta(routes, loads, r1, p1, r2, p2, dist, demands):
    route1 = routes[r1]
    route2 = routes[r2]
    u = route1[p1]
    v = route2[p2]

    a, b = node_neighbors(route1, p1)
    c, e = node_neighbors(route2, p2)

    delta_r1 = dist[a][v] + dist[v][b] - dist[a][u] - dist[u][b]
    delta_r2 = dist[c][u] + dist[u][e] - dist[c][v] - dist[v][e]

    diff_q = demands[v] - demands[u]
    return delta_r1 + delta_r2, loads[r1] + diff_q, loads[r2] - diff_q


def apply_swap(routes, loads, r1, p1, r2, p2, demands):
    u = routes[r1][p1]
    v = routes[r2][p2]
    routes[r1][p1] = v
    routes[r2][p2] = u
    diff_q = demands[v] - demands[u]
    loads[r1] += diff_q
    loads[r2] -= diff_q


def two_opt_delta(routes, r, i, j, dist):
    route = routes[r]
    p = 0 if i == 0 else route[i - 1]
    s = 0 if j == len(route) - 1 else route[j + 1]
    u = route[i]
    v = route[j]
    return dist[p][v] + dist[u][s] - dist[p][u] - dist[v][s]


def apply_two_opt(routes, r, i, j):
    routes[r][i : j + 1] = reversed(routes[r][i : j + 1])


def two_opt_star_delta(routes, loads, r1, p1, r2, p2, pref1, pref2, dist):
    route1 = routes[r1]
    route2 = routes[r2]

    x1 = 0 if p1 == 0 else route1[p1 - 1]
    y1 = 0 if p1 == len(route1) else route1[p1]
    x2 = 0 if p2 == 0 else route2[p2 - 1]
    y2 = 0 if p2 == len(route2) else route2[p2]

    delta_cost = dist[x1][y2] + dist[x2][y1] - dist[x1][y1] - dist[x2][y2]

    head1_load = pref1[p1]
    tail1_load = loads[r1] - head1_load
    head2_load = pref2[p2]
    tail2_load = loads[r2] - head2_load

    new_load_r1 = head1_load + tail2_load
    new_load_r2 = head2_load + tail1_load
    return delta_cost, new_load_r1, new_load_r2


def apply_two_opt_star(routes, loads, r1, p1, r2, p2, demands):
    head1 = routes[r1][:p1]
    tail1 = routes[r1][p1:]
    head2 = routes[r2][:p2]
    tail2 = routes[r2][p2:]

    routes[r1] = head1 + tail2
    routes[r2] = head2 + tail1
    loads[r1] = sum(demands[c] for c in routes[r1])
    loads[r2] = sum(demands[c] for c in routes[r2])
# Origin: own code (Kubilay Karaca)

from collections import Counter
from dataclasses import dataclass
import math
from numbers import Integral

from src.evaluation import total_cost


@dataclass
class FeasibilityResult:
    feasible: bool
    errors: list[str]
    cost: float | None
    loads: list[int]


def check_feasibility(instance, dist, routes, reported_cost=None):
    errors = []
    all_valid_customers = []
    valid_routes = []
    has_invalid_id = False

    for route_idx, route in enumerate(routes, start=1):
        valid_in_route = []
        for cid in route:
            if isinstance(cid, bool) or not isinstance(cid, Integral):
                has_invalid_id = True
                errors.append(
                    f"INVALID_ID: Rota #{route_idx} geçersiz müşteri numarası içeriyor: {cid}"
                )
            else:
                cid_int = int(cid)
                if cid_int == 0:
                    errors.append(
                        f"DEPOT_IN_ROUTE: Rota #{route_idx} içinde depo (0) yer alıyor."
                    )
                elif not (1 <= cid_int <= instance.n):
                    has_invalid_id = True
                    errors.append(
                        f"INVALID_ID: Rota #{route_idx} geçersiz müşteri numarası içeriyor: {cid_int}"
                    )
                else:
                    all_valid_customers.append(cid_int)
                    valid_in_route.append(cid_int)
        valid_routes.append(valid_in_route)

    counts = Counter(all_valid_customers)

    duplicates = sorted(cid for cid, cnt in counts.items() if cnt > 1)
    if duplicates:
        errors.append(
            f"DUPLICATE: Birden fazla ziyaret edilen müşteriler: {duplicates}"
        )

    missing = sorted(set(range(1, instance.n + 1)) - set(counts.keys()))
    if missing:
        errors.append(
            f"MISSING: Ziyaret edilmeyen müşteriler: {missing}"
        )

    loads = []
    for route_idx, valid_route in enumerate(valid_routes, start=1):
        load = sum(instance.demands[cid] for cid in valid_route)
        loads.append(load)
        if load > instance.Q:
            errors.append(
                f"OVERLOAD: Rota #{route_idx} yükü {load}, kapasite Q={instance.Q} değerini aşıyor."
            )

    non_empty_count = sum(1 for route in routes if len(route) > 0)
    if non_empty_count > instance.K:
        errors.append(
            f"TOO_MANY_ROUTES: {non_empty_count} aktif rota var, izin verilen en fazla K={instance.K}."
        )

    if has_invalid_id:
        cost = None
    else:
        cost = total_cost(routes, dist)
        if reported_cost is not None and not math.isclose(
            cost, reported_cost, rel_tol=1e-9, abs_tol=1e-6
        ):
            errors.append(
                f"COST_MISMATCH: Hesaplanan maliyet={cost}, raporlanan maliyet={reported_cost}."
            )

    return FeasibilityResult(
        feasible=(len(errors) == 0),
        errors=errors,
        cost=cost,
        loads=loads,
    )
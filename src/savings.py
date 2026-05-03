from itertools import combinations
from typing import List


def build_routes(customers: dict, vehicles: list, distances: dict) -> List[List[str]]:
    depot_id = "D0"
    customer_ids = [cid for cid in customers.keys() if cid != depot_id]
    routes = [{
        "route": [depot_id, cid, depot_id],
        "load": float(customers[cid]["demand"]),
        "customers": {cid},
    } for cid in customer_ids]

    savings_list = []
    for i, j in combinations(customer_ids, 2):
        savings = distances[(depot_id, i)] + distances[(depot_id, j)] - distances[(i, j)]
        savings_list.append((savings, i, j))
    savings_list.sort(reverse=True, key=lambda x: x[0])

    def find_route(customer_id):
        for route_data in routes:
            if customer_id in route_data["customers"]:
                return route_data
        return None

    for _, i, j in savings_list:
        route_i = find_route(i)
        route_j = find_route(j)
        if route_i is None or route_j is None or route_i is route_j:
            continue

        can_merge = route_i["route"][-2] == i and route_j["route"][1] == j
        if not can_merge:
            can_merge = route_j["route"][-2] == j and route_i["route"][1] == i
            if can_merge:
                route_i, route_j = route_j, route_i
                i, j = j, i

        if not can_merge:
            continue

        merged_load = route_i["load"] + route_j["load"]
        if merged_load > float(vehicles[0]["capacity"]):
            continue

        merged_route = route_i["route"][:-1] + route_j["route"][1:]
        merged_customers = route_i["customers"] | route_j["customers"]
        route_i["route"] = merged_route
        route_i["load"] = merged_load
        route_i["customers"] = merged_customers
        routes.remove(route_j)

        if len(routes) <= len(vehicles):
            break

    if len(routes) > len(vehicles):
        routes.sort(key=lambda item: len(item["route"]), reverse=True)
        assigned = routes[: len(vehicles)]
    else:
        assigned = routes

    result_routes = [item["route"] for item in assigned]
    return result_routes

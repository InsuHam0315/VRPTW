from typing import List


def build_routes(customers: dict, vehicles: list, distances: dict) -> List[List[str]]:
    depot_id = "D0"
    unvisited = {cid for cid in customers.keys() if cid != depot_id}
    routes = []

    for vehicle in vehicles:
        route = [depot_id]
        current = depot_id
        current_time = vehicle["start_time"]
        remaining_capacity = float(vehicle["capacity"])

        while True:
            candidates = [cid for cid in unvisited if float(customers[cid]["demand"]) <= remaining_capacity]
            if not candidates:
                break
            nearest = min(candidates, key=lambda cid: distances[(current, cid)])
            travel_time = distances[(current, nearest)]
            service_time = float(customers[nearest]["service_time"])
            current_time += travel_time + service_time
            remaining_capacity -= float(customers[nearest]["demand"])
            route.append(nearest)
            unvisited.remove(nearest)
            current = nearest
        route.append(depot_id)
        routes.append(route)
        if not unvisited:
            break

    return routes

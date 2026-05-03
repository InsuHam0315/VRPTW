from typing import List


def build_routes(customers: dict, vehicles: list, distances: dict) -> List[List[str]]:
    depot_id = "D0"
    unvisited = {cid for cid in customers.keys() if cid != depot_id}
    routes = []

    alpha = 1.0
    beta = 100.0
    gamma = 0.2
    delta = 0.5
    epsilon = 10.0

    for vehicle in vehicles:
        route = [depot_id]
        current = depot_id
        current_time = vehicle["start_time"]
        remaining_capacity = float(vehicle["capacity"])

        while True:
            candidates = []
            for cid in unvisited:
                demand = float(customers[cid]["demand"])
                if demand > remaining_capacity:
                    continue
                distance = distances[(current, cid)]
                estimated_arrival = current_time + distance
                tw_start = float(customers[cid]["tw_start"])
                tw_end = float(customers[cid]["tw_end"])
                lateness = max(0.0, estimated_arrival - tw_end)
                waiting = max(0.0, tw_start - estimated_arrival)
                urgency = 1.0 / max(1.0, tw_end - estimated_arrival)
                capacity_penalty = 0.0
                score = (
                    alpha * distance
                    + beta * lateness
                    + gamma * waiting
                    + delta * urgency
                    + epsilon * capacity_penalty
                )
                candidates.append((score, cid, distance, estimated_arrival, waiting))

            if not candidates:
                break

            candidates.sort(key=lambda item: item[0])
            _, chosen, travel_time, estimated_arrival, waiting = candidates[0]
            service_time = float(customers[chosen]["service_time"])
            current_time = estimated_arrival + waiting + service_time
            remaining_capacity -= float(customers[chosen]["demand"])
            route.append(chosen)
            unvisited.remove(chosen)
            current = chosen

            if not unvisited:
                break

        route.append(depot_id)
        routes.append(route)
        if not unvisited:
            break

    return routes

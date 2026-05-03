from typing import List


def evaluate_routes(customers: dict, vehicles: list, routes: list, distances: dict, scenario_name: str, algorithm_name: str, runtime_sec: float) -> dict:
    depot_id = "D0"
    all_customers = {cid for cid in customers.keys() if cid != depot_id}
    visited = set()
    total_distance = 0.0
    time_window_violations = 0

    for route_index, route in enumerate(routes):
        if len(route) <= 2:
            continue
        vehicle_start_time = vehicles[route_index]["start_time"] if route_index < len(vehicles) else 0.0
        current_time = vehicle_start_time
        for prev, curr in zip(route[:-1], route[1:]):
            segment = distances[(prev, curr)]
            total_distance += segment
            if curr == depot_id:
                current_time += segment
                continue
            arrival = current_time + segment
            tw_start = float(customers[curr]["tw_start"])
            tw_end = float(customers[curr]["tw_end"])
            if arrival > tw_end:
                time_window_violations += 1
            waiting = max(0.0, tw_start - arrival)
            service_time = float(customers[curr]["service_time"])
            current_time = arrival + waiting + service_time
            visited.add(curr)

    unvisited_customers = len(all_customers - visited)
    used_vehicles = sum(1 for route in routes if len(route) > 2)
    feasible = unvisited_customers == 0 and time_window_violations == 0 and used_vehicles <= len(vehicles)

    return {
        "scenario": scenario_name,
        "algorithm": algorithm_name,
        "total_distance": round(total_distance, 2),
        "used_vehicles": used_vehicles,
        "time_window_violations": time_window_violations,
        "unvisited_customers": unvisited_customers,
        "runtime_sec": round(runtime_sec, 4),
        "feasible": feasible,
        "routes": routes,
    }

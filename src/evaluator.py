from collections import Counter


def evaluate_routes(customers: dict, vehicles: list, routes: list, distances: dict, scenario_name: str, algorithm_name: str, runtime_sec: float) -> dict:
    depot_id = "D0"
    all_customers = {cid for cid in customers.keys() if cid != depot_id}
    visit_counts = Counter()
    total_distance = 0.0
    time_window_violations = 0
    capacity_feasible = len(routes) <= len(vehicles)

    for route_index, route in enumerate(routes):
        if len(route) <= 2:
            continue

        vehicle = vehicles[route_index] if route_index < len(vehicles) else None
        vehicle_start_time = vehicle["start_time"] if vehicle is not None else 0.0
        vehicle_capacity = float(vehicle["capacity"]) if vehicle is not None else 0.0
        route_load = 0.0
        current_time = vehicle_start_time

        for prev, curr in zip(route[:-1], route[1:]):
            segment = distances.get((prev, curr), 0.0)
            total_distance += segment
            if curr == depot_id:
                current_time += segment
                continue

            route_load += float(customers[curr]["demand"])
            arrival = current_time + segment
            tw_start = float(customers[curr]["tw_start"])
            tw_end = float(customers[curr]["tw_end"])
            if arrival > tw_end:
                time_window_violations += 1
            waiting = max(0.0, tw_start - arrival)
            service_time = float(customers[curr]["service_time"])
            current_time = arrival + waiting + service_time
            visit_counts[curr] += 1

        if vehicle is None or route_load > vehicle_capacity:
            capacity_feasible = False

        if vehicle is None or route_load > vehicle_capacity:
            capacity_feasible = False

    unvisited_customers = len(all_customers - visited)
    used_vehicles = sum(1 for route in routes if len(route) > 2)
    served_all = unvisited_customers == 0
    strict_feasible = served_all and capacity_feasible and time_window_violations == 0
    feasible = served_all and capacity_feasible

    return {
        "scenario": scenario_name,
        "algorithm": algorithm_name,
        "total_distance": round(total_distance, 2),
        "used_vehicles": used_vehicles,
        "time_window_violations": time_window_violations,
        "unvisited_customers": unvisited_customers,
        "served_all": served_all,
        "capacity_feasible": capacity_feasible,
        "strict_feasible": strict_feasible,
        "feasible": feasible,
        "runtime_sec": round(runtime_sec, 4),
        "routes": routes,
    }

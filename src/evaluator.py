from collections import Counter


def evaluate_routes(customers: dict, vehicles: list, routes: list, distances: dict, scenario_name: str, algorithm_name: str, runtime_sec: float) -> dict:
    depot_id = "D0"
    all_customers = {cid for cid in customers.keys() if cid != depot_id}
    visit_counts = Counter()
    total_distance = 0.0
    time_window_violations = 0
    capacity_violations = 0
    vehicle_time_violations = 0
    invalid_customer_visits = 0
    max_route_load = 0.0

    for route_index, route in enumerate(routes):
        if len(route) <= 2:
            continue

        vehicle = vehicles[route_index] if route_index < len(vehicles) else None
        current_time = float(vehicle["start_time"]) if vehicle else 0.0
        route_load = 0.0

        for prev, curr in zip(route[:-1], route[1:]):
            segment = distances.get((prev, curr), 0.0)
            total_distance += segment
            if curr == depot_id:
                current_time += segment
                continue
            if curr not in customers:
                invalid_customer_visits += 1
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

        max_route_load = max(max_route_load, route_load)
        if vehicle is None or route_load > float(vehicle["capacity"]):
            capacity_violations += 1
        if vehicle is not None and current_time > float(vehicle["end_time"]):
            vehicle_time_violations += 1

    visited_customers = set(visit_counts.keys())
    duplicate_customer_visits = sum(count - 1 for count in visit_counts.values() if count > 1)
    unvisited_customers = len(all_customers - visited_customers)
    used_vehicles = sum(1 for route in routes if len(route) > 2)
    vehicle_count_feasible = used_vehicles <= len(vehicles)
    route_integrity_feasible = invalid_customer_visits == 0 and duplicate_customer_visits == 0 and vehicle_count_feasible
    served_all = unvisited_customers == 0
    capacity_feasible = capacity_violations == 0
    feasible = served_all and capacity_feasible and route_integrity_feasible
    strict_feasible = feasible and time_window_violations == 0 and vehicle_time_violations == 0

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
        "capacity_violations": capacity_violations,
        "vehicle_time_violations": vehicle_time_violations,
        "invalid_customer_visits": invalid_customer_visits,
        "duplicate_customer_visits": duplicate_customer_visits,
        "max_route_load": round(max_route_load, 2),
        "routes": routes,
    }

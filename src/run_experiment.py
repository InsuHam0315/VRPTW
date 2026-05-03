import argparse
import json
import os
import time
from pathlib import Path

import pandas as pd

import data_loader
import distance_matrix
import evaluator
import nearest_neighbor
import savings
import proposed_heuristic


def run_scenario(scenario_name: str, data_paths: dict, output_dir: str) -> tuple:
    customers = data_loader.load_customers(data_paths["customers"], data_paths[f"scenario_{scenario_name.lower()}"])
    vehicles = data_loader.load_vehicles(data_paths["vehicles"])
    distances = distance_matrix.compute_distance_matrix(customers)

    scenario_label = f"scenario_{scenario_name.lower()}"
    results = []
    routes_summary = {}

    algorithms = [
        ("Nearest Neighbor", nearest_neighbor.build_routes),
        ("Clarke-Wright Savings", savings.build_routes),
        ("Proposed Constraint-aware Heuristic", proposed_heuristic.build_routes),
    ]

    for algorithm_name, algorithm_func in algorithms:
        start_time = time.time()
        routes = algorithm_func(customers, vehicles, distances)
        runtime_sec = time.time() - start_time
        evaluation = evaluator.evaluate_routes(
            customers,
            vehicles,
            routes,
            distances,
            scenario_name,
            algorithm_name,
            runtime_sec,
        )
        results.append({
            "scenario": evaluation["scenario"],
            "algorithm": evaluation["algorithm"],
            "total_distance": evaluation["total_distance"],
            "used_vehicles": evaluation["used_vehicles"],
            "time_window_violations": evaluation["time_window_violations"],
            "unvisited_customers": evaluation["unvisited_customers"],
            "served_all": evaluation["served_all"],
            "capacity_feasible": evaluation["capacity_feasible"],
            "strict_feasible": evaluation["strict_feasible"],
            "feasible": evaluation["feasible"],
            "runtime_sec": evaluation["runtime_sec"],
        })
        routes_summary[algorithm_name] = routes

    os.makedirs(output_dir, exist_ok=True)
    csv_path = os.path.join(output_dir, f"{scenario_label}_results.csv")
    json_path = os.path.join(output_dir, f"{scenario_label}_routes.json")
    pd.DataFrame(results).to_csv(csv_path, index=False)
    with open(json_path, "w", encoding="utf-8") as handle:
        json.dump(routes_summary, handle, indent=2)

    return results


def main():
    parser = argparse.ArgumentParser(description="Run VRPTW lightweight experiment.")
    parser.add_argument("--scenario", choices=["A", "B", "all"], required=True)
    args = parser.parse_args()

    root_dir = Path(__file__).resolve().parent.parent
    data_paths = data_loader.get_data_paths(str(root_dir))
    output_dir = str(root_dir / "results")

    all_results = []
    if args.scenario.lower() in ["a", "all"]:
        all_results.extend(run_scenario("a", data_paths, output_dir))
    if args.scenario.lower() in ["b", "all"]:
        all_results.extend(run_scenario("b", data_paths, output_dir))

    if args.scenario.lower() == "all":
        combined_path = os.path.join(output_dir, "all_results.csv")
        pd.DataFrame(all_results).to_csv(combined_path, index=False)
        print(f"Saved combined results to {combined_path}")

    print("Experiment completed.")


if __name__ == "__main__":
    main()

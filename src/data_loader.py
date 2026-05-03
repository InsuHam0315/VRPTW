import os
import pandas as pd


def load_customers(customers_file: str, scenario_file: str) -> dict:
    customers = pd.read_csv(customers_file, dtype={"customer_id": str}).copy()
    scenario = pd.read_csv(scenario_file, dtype={"customer_id": str})
    merged = customers.merge(scenario, on="customer_id", how="left")
    merged["tw_start"] = merged["tw_start"].fillna(0).astype(float)
    merged["tw_end"] = merged["tw_end"].fillna(1e9).astype(float)
    merged["service_time"] = merged["service_time"].astype(float)
    merged["demand"] = merged["demand"].astype(float)
    customers_by_id = merged.set_index("customer_id").to_dict(orient="index")
    return customers_by_id


def load_vehicles(vehicles_file: str) -> list:
    vehicles = pd.read_csv(vehicles_file, dtype={"vehicle_id": str}).copy()
    vehicles["capacity"] = vehicles["capacity"].astype(float)
    vehicles["start_time"] = vehicles["start_time"].astype(float)
    vehicles["end_time"] = vehicles["end_time"].astype(float)
    return vehicles.to_dict(orient="records")


def get_data_paths(root_dir: str) -> dict:
    data_dir = os.path.join(root_dir, "data")
    return {
        "customers": os.path.join(data_dir, "customers_base.csv"),
        "vehicles": os.path.join(data_dir, "vehicles.csv"),
        "scenario_a": os.path.join(data_dir, "scenario_a_time_windows.csv"),
        "scenario_b": os.path.join(data_dir, "scenario_b_time_windows.csv"),
    }

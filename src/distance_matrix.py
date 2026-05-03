import math


def compute_distance_matrix(customers: dict) -> dict:
    distance = {}
    for i, a in customers.items():
        for j, b in customers.items():
            dx = float(a["x"]) - float(b["x"])
            dy = float(a["y"]) - float(b["y"])
            distance[(i, j)] = math.hypot(dx, dy)
    return distance

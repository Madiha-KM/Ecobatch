"""Run:  python run_batching.py     Member 3 imports run_batching()."""
import os

import pandas as pd

from engine.clustering import make_batches, plan
from engine.routing import Router

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def run_batching(window=10, max_orders=4, orders=None, router=None):
    router = router or Router(DATA_DIR)
    if orders is None:
        orders = pd.read_csv(os.path.join(DATA_DIR, "orders_50.csv"))
    orders = orders.copy()
    orders["order_time"] = pd.to_datetime(orders.order_time)
    orders["ready"] = orders.order_time + pd.to_timedelta(orders.prep_time_min, unit="m")

    rows = []
    for n, b in enumerate(make_batches(orders, router, window, max_orders), 1):
        depart, route, km, worst = plan(b["orders"], router, window)
        rows.append({
            "batch_id": f"B{n:02d}",
            "order_ids": [o.order_id for o in b["orders"]],
            "stops": route,
            "depart_time": depart,
            "batched_km": km,
            "separate_km": sum(router.length([o.restaurant_id]) for o in b["orders"]),
            "max_extra_min": worst,
            "route_coords": router.coords(route),
            "separate_coords": [router.coords([o.restaurant_id]) for o in b["orders"]],
        })
    batches = pd.DataFrame(rows)
    summary = {
        "orders": len(orders),
        "riders_separate": len(orders),
        "riders_batched": len(batches),
        "km_separate": round(float(batches.separate_km.sum()), 2),
        "km_batched": round(float(batches.batched_km.sum()), 2),
        "avg_worst_extra_min_shared": round(
            float(batches[batches.order_ids.str.len() > 1].max_extra_min.mean()), 1),
        "max_extra_min": round(float(batches.max_extra_min.max()), 1),
    }
    summary["km_saved"] = round(summary["km_separate"] - summary["km_batched"], 2)
    return batches, summary


if __name__ == "__main__":
    batches, summary = run_batching()
    cols = ["batch_id", "order_ids", "stops", "batched_km", "separate_km", "max_extra_min"]
    batches[cols].round(2).to_csv(os.path.join(DATA_DIR, "batches.csv"), index=False)
    print(batches[batches.order_ids.str.len() > 1][cols].round(2).to_string(index=False))
    print(summary)

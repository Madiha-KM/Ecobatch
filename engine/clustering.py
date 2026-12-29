"""Group nearby restaurants, then build rider batches."""
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN

SPEED_KMH = 25    # assumed average motorcycle speed
PICKUP_MIN = 2    # assumed minutes lost per extra pickup stop
EPS_KM = 0.8      # restaurants this close by road can be neighbours


def group_restaurants(ids, router):
    """DBSCAN on road distance (average of both directions)."""
    d = np.array([[(router.km(a, b) + router.km(b, a)) / 2 for b in ids] for a in ids])
    labels = DBSCAN(eps=EPS_KM, min_samples=1, metric="precomputed").fit_predict(d)
    return dict(zip(ids, labels))


def plan(orders, router, window):
    """Return (depart_time, route, km, worst_delay) for orders sharing one rider."""
    route, km = router.best_route([o.restaurant_id for o in orders])
    depart = max(o.ready for o in orders)
    worst = 0.0
    for o in orders:
        waiting = (depart - o.ready).total_seconds() / 60
        i = route.index(o.restaurant_id)
        extra_km = router.length(route[i:]) - router.length([o.restaurant_id])
        extra = waiting + extra_km / SPEED_KMH * 60 + (len(route) - 1) * PICKUP_MIN
        worst = max(worst, extra)
    return depart, route, km, worst


def make_batches(orders, router, window=10, max_orders=4):
    if not 0 <= window <= 15:
        raise ValueError("window must be between 0 and 15 minutes")
    groups = group_restaurants(sorted(orders.restaurant_id.unique()), router)
    batches = []  # each: {"orders": [...], "group": id or None for urgent}

    for o in orders.sort_values("order_time").itertuples():
        if o.urgent:
            batches.append({"orders": [o], "group": None})
            continue
        best, best_added = None, None
        for b in batches:
            if b["group"] != groups[o.restaurant_id] or len(b["orders"]) >= max_orders:
                continue
            depart, _, km, _ = plan(b["orders"], router, window)
            if o.order_time > depart:       # rider has already left
                continue
            _, _, new_km, worst = plan(b["orders"] + [o], router, window)
            added = new_km - km
            # join only if nobody is delayed too long AND it saves distance
            if worst <= window and added < router.length([o.restaurant_id]):
                if best_added is None or added < best_added:
                    best, best_added = b, added
        if best:
            best["orders"].append(o)
        else:
            batches.append({"orders": [o], "group": groups[o.restaurant_id]})
    return batches

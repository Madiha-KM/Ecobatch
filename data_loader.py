"""
EcoBatch — Member 1: Geospatial & Data Lead
OSMnx 2.2.0 compatible version (Miniforge environment, Python 3.12)
"""
import os
import numpy as np
import pandas as pd
import networkx as nx
import osmnx as ox
from datetime import datetime, timedelta
from math import radians, sin, cos, sqrt, atan2

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

# OSMnx 2.x bbox order: (left, bottom, right, top)
# = (west lon, south lat, east lon, north lat)
BBOX = (55.424, 25.384, 55.445, 25.414)
GRAPH_PATH = os.path.join(DATA_DIR, "ajman.graphml")

LOCATIONS = [
    ("HUB_GATE", "LSBU Ajman Campus Hub", "hub", 0, 25.393292, 55.430936),

    ("R01", "New Launch Restaurant",            "burger",    9, 25.407875, 55.438063),
    ("R02", "Al Masriya Restaurant",            "indian",    7, 25.408477, 55.436614),
    ("R03", "Sindh Shahbaz Restaurant",         "indian",    2, 25.395897, 55.431795),
    ("R04", "Nayaab Hyderabad Restaurant",      "indian",    4, 25.394259, 55.431162),
    ("R05", "Nahdi Mandi Restaurant",           "indian",    1, 25.394647, 55.429799),
    ("R06", "Al Farooj Al Shami",               "shawarma",  1, 25.395015, 55.429241),
    ("R07", "Baba Fatayer Cafeteria",           "bakery",    2, 25.392571, 55.429611),
    ("R08", "Bukhari Al Khaleej Restaurant",    "indian",    3, 25.394784, 55.433404),
    ("R09", "Al Haiba Cafe",                    "cafe",      5, 25.390158, 55.433622),
    ("R10", "Koukh Al Shay",                    "cafe",      4, 25.389654, 55.433705),
    ("R11", "Tea Karak Cafeteria",              "cafe",      6, 25.389450, 55.434761),
    ("R12", "Twins Cafe",                       "cafe",      5, 25.391534, 55.435710),
    ("R13", "Bawabat Al Quds Restaurant",       "shawarma",  5, 25.392587, 55.436340),
    ("R14", "Ibn Al Sham Restaurant",           "shawarma",  3, 25.391885, 55.437265),
    ("R15", "Mandi Alsultan Restaurant",        "indian",    4, 25.391446, 55.439572),
]


def download_or_load_graph():
    if os.path.exists(GRAPH_PATH):
        print("Loading cached graph...")
        return ox.load_graphml(GRAPH_PATH)

    print("Downloading OSM graph (one-time, needs internet)...")
    G = ox.graph_from_bbox(BBOX, network_type="drive")
    ox.save_graphml(G, GRAPH_PATH)
    print(f"Saved: {len(G.nodes)} nodes, {len(G.edges)} edges")
    return G


def build_locations_df():
    df = pd.DataFrame(LOCATIONS, columns=["id", "name", "category", "prep_time_min", "lat", "lon"])
    df.to_csv(os.path.join(DATA_DIR, "locations.csv"), index=False)
    return df


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * R * atan2(sqrt(a), sqrt(1 - a))


def build_distance_matrix(G, locations_df):
    locations_df["node"] = [
        ox.distance.nearest_nodes(G, X=row.lon, Y=row.lat)
        for row in locations_df.itertuples()
    ]
    restaurants = locations_df[locations_df.category != "hub"]
    hubs = locations_df[locations_df.category == "hub"]

    rows = []
    for r in restaurants.itertuples():
        for h in hubs.itertuples():
            try:
                dist_km = nx.shortest_path_length(G, r.node, h.node, weight="length") / 1000.0
            except nx.NetworkXNoPath:
                dist_km = haversine_km(r.lat, r.lon, h.lat, h.lon) * 1.3
            rows.append({
                "restaurant_id": r.id,
                "hub_id": h.id,
                "road_distance_km": round(dist_km, 3),
            })
    return pd.DataFrame(rows)


def generate_orders(locations_df, n_orders=50, seed=42):
    rng = np.random.default_rng(seed)
    restaurants = locations_df[locations_df.category != "hub"].reset_index(drop=True)
    base_day = datetime(2026, 1, 15)
    rows = []
    for i in range(n_orders):
        r = restaurants.iloc[rng.integers(0, len(restaurants))]
        if rng.random() < 0.8:
            ts = base_day.replace(hour=12) + timedelta(minutes=float(rng.uniform(0, 90)))
        else:
            ts = base_day.replace(hour=11) + timedelta(minutes=float(rng.uniform(0, 210)))
        prep = max(1, int(round(r.prep_time_min * rng.uniform(0.8, 1.2))))
        rows.append({
            "order_id": f"O{i+1:03d}",
            "restaurant_id": r.id,
            "order_time": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "prep_time_min": prep,
            "urgent": rng.random() < 0.25,
            "items": int(rng.integers(1, 3)),
            "student_id": f"S{rng.integers(1000, 9999)}",
        })
    df = pd.DataFrame(rows).sort_values("order_time").reset_index(drop=True)
    df.to_csv(os.path.join(DATA_DIR, "orders_50.csv"), index=False)
    return df


if __name__ == "__main__":
    print("Step 1: Graph...")
    G = download_or_load_graph()
    print(f"  Nodes: {len(G.nodes)}, Edges: {len(G.edges)}")
    print("Step 2: Locations...")
    locs = build_locations_df()
    print("Step 3: Distance matrix...")
    dm = build_distance_matrix(G, locs)
    dm.to_csv(os.path.join(DATA_DIR, "distance_matrix.csv"), index=False)
    print("Step 4: Orders...")
    orders = generate_orders(locs)
    print(f"Done. Files: {os.listdir(DATA_DIR)}")

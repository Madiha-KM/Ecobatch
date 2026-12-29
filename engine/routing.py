"""Road distances (one-way rules obeyed) and best pickup order."""
import os
from itertools import permutations

import networkx as nx
import osmnx as ox
import pandas as pd

HUB = "HUB_GATE"


class Router:
    def __init__(self, data_dir):
        self.G = ox.load_graphml(os.path.join(data_dir, "ajman.graphml"))
        locs = pd.read_csv(os.path.join(data_dir, "locations.csv")).set_index("id")
        nodes = ox.distance.nearest_nodes(self.G, X=locs.lon.values, Y=locs.lat.values)
        self.node = dict(zip(locs.index, nodes))
        self._km, self._path = {}, {}
        for a in locs.index:
            dist, path = nx.single_source_dijkstra(self.G, self.node[a], weight="length")
            for b in locs.index:
                self._km[a, b] = dist[self.node[b]] / 1000
                self._path[a, b] = path[self.node[b]]

    def km(self, a, b):
        return self._km[a, b]

    def length(self, stops):
        """km from the first restaurant, through the others, to the hub."""
        full = list(stops) + [HUB]
        return sum(self.km(a, b) for a, b in zip(full, full[1:]))

    def best_route(self, restaurants):
        """Try every pickup order (at most 4! = 24) and keep the shortest."""
        unique = sorted(set(restaurants))
        best = min(permutations(unique), key=self.length)
        return list(best), self.length(best)

    def coords(self, stops):
        """(lat, lon) points along the roads, ready for folium.PolyLine."""
        full = list(stops) + [HUB]
        points = []
        for a, b in zip(full, full[1:]):
            path = self._path[a, b]
            for u, v in zip(path, path[1:]):
                edge = min(self.G[u][v].values(), key=lambda e: e["length"])
                if "geometry" in edge:  # curved road
                    points += [(y, x) for x, y in edge["geometry"].coords]
                else:
                    points += [(self.G.nodes[n]["y"], self.G.nodes[n]["x"]) for n in (u, v)]
        return points

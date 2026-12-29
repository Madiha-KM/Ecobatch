import osmnx as ox
import pandas as pd
import folium

G = ox.load_graphml("data/ajman.graphml")
locs = pd.read_csv("data/locations.csv")

m = folium.Map(location=[25.393292, 55.430936], zoom_start=14)
for _, row in locs.iterrows():
    color = "green" if row["category"] == "hub" else "blue"
    folium.Marker(
        [row["lat"], row["lon"]],
        popup=f"{row['name']} ({row['category']})",
        icon=folium.Icon(color=color),
    ).add_to(m)

m.save("data/preview_map.html")
print("Saved data/preview_map.html — open it in your browser")
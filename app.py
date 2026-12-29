"""EcoBatch dashboard (Member 3).  Run:  streamlit run app.py"""
import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from engine.routing import Router
from run_batching import DATA_DIR, run_batching

# Assumptions (Member 4 should confirm these)
CO2_PER_KM, LITRES_PER_KM, AED_PER_LITRE = 0.11, 0.025, 2.8

st.set_page_config(page_title="EcoBatch", layout="wide")


@st.cache_resource
def get_router():
    return Router(DATA_DIR)


router = get_router()
locs = pd.read_csv(f"{DATA_DIR}/locations.csv").set_index("id")
rush = pd.read_csv(f"{DATA_DIR}/orders_50.csv")
if "orders" not in st.session_state:
    st.session_state.orders = rush.head(0)

st.title("EcoBatch")
st.caption("Green delivery batching to the LSBU Ajman campus hub (simulation)")

with st.sidebar:
    window = st.slider("Max extra wait (min)", 0, 15, 10)
    st.header("Place a live order")
    rid = st.selectbox("Restaurant", locs.index[1:], format_func=lambda i: locs.loc[i, "name"])
    minute = st.number_input("Minutes after 12:00", 0, 90, 0)
    mode = st.radio("Delivery type", ["Eco-Batch", "Instant"])
    if st.button("Place Live Order"):
        old = st.session_state.orders
        new = pd.DataFrame([{
            "order_id": f"L{len(old) + 1:03d}", "restaurant_id": rid,
            "order_time": str(pd.Timestamp("2026-01-15 12:00") + pd.Timedelta(minutes=minute)),
            "prep_time_min": int(locs.loc[rid, "prep_time_min"]), "urgent": mode == "Instant"}])
        st.session_state.orders = new if old.empty else pd.concat([old, new], ignore_index=True)
    if st.button("50-Order Lunch Rush"):
        st.session_state.orders = rush.copy()
    show_red = st.checkbox("Show routes without batching (red)", value=True)
    if st.button("Reset"):
        st.session_state.orders = rush.head(0)

orders = st.session_state.orders
m = folium.Map(location=[locs.lat["HUB_GATE"], locs.lon["HUB_GATE"]], zoom_start=15)
batches = None

if orders.empty:
    st.info("Place an order or press 50-Order Lunch Rush.")
else:
    batches, s = run_batching(window=window, orders=orders, router=router)
    km = s["km_saved"]
    cards = st.columns(5)
    cards[0].metric("Riders saved", s["riders_separate"] - s["riders_batched"])
    cards[1].metric("Km saved", f"{km:.2f}")
    cards[2].metric("CO2 reduced (kg)", f"{km * CO2_PER_KM:.2f}")
    cards[3].metric("Fuel saved (L)", f"{km * LITRES_PER_KM:.2f}")
    cards[4].metric("Green Credits (AED)", f"{km * LITRES_PER_KM * AED_PER_LITRE / 2:.2f}")
    st.write(f"{s['orders']} orders, {s['riders_batched']} rider trips, "
             f"longest estimated extra wait {s['max_extra_min']} min")
    urgent = dict(zip(orders.order_id, orders.urgent))
    batches["type"] = batches.order_ids.apply(
        lambda ids: "Instant" if urgent[ids[0]] else ("Eco shared" if len(ids) > 1 else "Eco alone"))
    if show_red:
        for row in batches.itertuples():
            for line in row.separate_coords:
                folium.PolyLine(line, color="red", weight=10, opacity=0.3).add_to(m)
    for row in batches[batches.type != "Instant"].itertuples():
        folium.PolyLine(row.route_coords, color="green", weight=6, tooltip=f"{row.batch_id}: {row.type}").add_to(m)
    for row in batches[batches.type == "Instant"].itertuples():
        folium.PolyLine(row.route_coords, color="blue", weight=3, dash_array="8 10",
                        tooltip=f"{row.batch_id}: Instant").add_to(m)

for i, p in locs.iterrows():
    folium.CircleMarker([p.lat, p.lon], radius=9 if i == "HUB_GATE" else 5, tooltip=p["name"],
                        color="black" if i == "HUB_GATE" else "gray", fill=True).add_to(m)

st.caption("Green: Eco-Batch trips. Blue dashed: Instant trips. Red: one rider per order (without batching).")
st_folium(m, height=500, use_container_width=True, returned_objects=[])

if batches is not None:
    table = batches[["batch_id", "type", "order_ids", "stops", "batched_km", "separate_km", "max_extra_min"]].copy()
    table["order_ids"] = table.order_ids.str.join(", ")
    table["stops"] = table.stops.apply(lambda ids: " > ".join(locs.loc[i, "name"] for i in ids))
    st.dataframe(table.round(2), hide_index=True)

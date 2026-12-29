# EcoBatch - Green-Delivery Batching & Campus Micro-Hub Optimizer 
AI-powered green delivery batching and route optimization prototype for LSBU Ajman.

**TECHNOVATE 2026 — TechSpark (Green AI)**  
**Level 5 | Competition Date: 29 December 2026**  
**LSBU Ajman Campus**

EcoBatch is an AI-powered delivery batching and route optimization prototype that groups nearby food orders within a configurable eco-window and routes them as consolidated multi-pickup trips to a single campus micro-hub.

---

## Team Members
- **Afifah Juveria** — [4600293]
- **Jesira Farvin** — [4600315]
- **Madiha Khadijah** — [4600319]
- **Shara Fathima** — [4600339]

---

## What It Does
- Groups nearby restaurants using **DBSCAN** on real road distances (OpenStreetMap / OSMnx).
- Applies an **Eco-Window** (0–15 min, default 10 min) to decide which non-urgent orders can be batched.
- Limits batches to **4 orders per rider** and only joins an order if it saves distance and keeps everyone within the wait window.
- Finds the shortest multi-pickup route using **Dijkstra on one-way roads** plus exact permutation search for up to 4 stops.
- Displays red (unbatched) vs. green (Eco-Batch) vs. blue dashed (Instant) routes on an interactive Ajman map.
- Calculates km saved, CO₂ reduced, fuel saved, and student **Green Credits** (50% of fuel cost savings).

---

## Project Structure

```text
ecobatch/
├── app.py                # Streamlit dashboard & Folium map
├── metrics.py            # Sustainability & Green Credits calculations
├── run_batching.py       # Main batching runner
├── data_loader.py        # Data preparation helper
├── preview_map.py        # Optional quick map preview
├── environment.yml       # Conda environment
├── engine/
│   ├── clustering.py     # DBSCAN restaurant clustering + batching rules
│   └── routing.py        # Dijkstra road distances + optimal pickup order
└── data/
    ├── ajman.graphml     # Cached Ajman road graph (offline ready)
    ├── locations.csv     # LSBU hub + 15 real restaurants
    ├── orders_50.csv     # 50 synthetic lunch-rush orders
    └── batches.csv       # Output batches from last run
```

---

## Requirements & Setup

1. Install **Miniforge** from [conda-forge.org/download](https://conda-forge.org/download/).
2. Open **Miniforge Prompt** from the Windows Start menu.
3. Navigate to the `ecobatch` folder:

```bash
cd "C:\Users\YOURNAME\Downloads\ecobatch"
```

4. Create and activate the environment:

```bash
conda env create -f environment.yml
conda activate ecobatch
conda install -c conda-forge streamlit streamlit-folium
```

---

## How to Run

### Test the batching engine (terminal)
```bash
python run_batching.py
```
Expected output includes:
- `'riders_separate': 50`
- `'riders_batched': 41`
- `'km_separate': 83.13`
- `'km_batched': 70.32`
- `'km_saved': 12.81`

### Launch the interactive dashboard
```bash
streamlit run app.py
```
Open the browser link shown in the terminal (usually `http://localhost:8501`).

In the dashboard:
- Press **50-Order Lunch Rush** to load the 50-order simulation.
- Move **Max extra wait (min)** to compare 0, 5, 10, and 15-minute windows.
- Use **Place a live order** to add an instant or Eco-Batch order.
- View red (unbatched), green (Eco-Batch), and blue dashed (Instant) routes.

---

## Results (50 Synthetic Orders, 10-Minute Window)

| Metric | Value |
|---|---|
| Rider trips | 50 → 41 (**18% fewer trips**) |
| Distance | 83.13 km → 70.32 km (**12.81 km saved, ~15%**) |
| CO₂ reduced | **1.41 kg** |
| Fuel saved | **0.32 L** |
| Green Credits | **0.45 AED** |

---

## Assumptions
- 50 synthetic orders; 35 non-urgent orders eligible for Eco-Batch.
- Default wait window: 10 minutes; maximum 4 orders per rider.
- Average rider speed: 25 km/h; 2 minutes per extra pickup.
- A rider is always available; travel to the first restaurant is excluded.
- Emission factor: 0.11 kg CO₂/km; fuel use: 0.025 L/km; petrol price: AED 2.80/L.
- Green Credits = 50% of estimated fuel cost savings.

---

## Notes
- DBSCAN groups **nearby restaurants by road distance**; batching rules then decide which orders share a rider.
- Within each batch, the route is exact (all permutations for ≤4 stops).
- Batch assignment is greedy, so the overall plan is not guaranteed globally optimal.
- One-way road rules are respected via directed Dijkstra paths.
- Road data © OpenStreetMap contributors

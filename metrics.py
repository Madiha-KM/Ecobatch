"""EcoBatch metrics (Member 4).  Run from the ecobatch folder:  python metrics.py"""
CO2_PER_KM = 0.11    # kg CO2 per km
LITRES_PER_KM = 0.025  # Litres of fuel per km
AED_PER_LITRE = 2.80    # AED per litre
STUDENT_SHARE = 0.5     # share of fuel money returned as Green Credits


def impact(km_saved):
    """Turn km saved into CO2, fuel, money and the Green Credits split."""
    litres = km_saved * LITRES_PER_KM
    aed = litres * AED_PER_LITRE
    return {
        "co2_kg": km_saved * CO2_PER_KM,
        "fuel_l": litres,
        "fuel_aed": aed,
        "green_credits_aed": aed * STUDENT_SHARE,
        "platform_aed": aed * (1 - STUDENT_SHARE),
    }


def benchmark(windows=(0, 5, 10, 15)):
    """Compare each waiting limit with one rider per order."""
    from run_batching import DATA_DIR, run_batching
    from engine.routing import Router

    router = Router(DATA_DIR)
    rows = []
    for window in windows:
        _, s = run_batching(window=window, router=router)
        rows.append({"window_min": window, "trips": s["riders_batched"],
                     "km_saved": s["km_saved"], "max_extra_min": s["max_extra_min"],
                     **impact(s["km_saved"])})
    return rows


if __name__ == "__main__":
    import pandas as pd
    print(pd.DataFrame(benchmark()).round(2).to_string(index=False))

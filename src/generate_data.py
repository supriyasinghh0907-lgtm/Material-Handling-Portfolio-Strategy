"""Generate a SIMULATED material-handling product portfolio.

Every number here is illustrative. Product lines, prices and market figures are
assumptions for a fictional OEM ("Northline Lift"), not any real company's data.
"""
import numpy as np, pandas as pd
from pathlib import Path

SEED = 7
OUT = Path(__file__).resolve().parents[1] / "data"

# name, category, stage, rev_2026 ($M), 3-yr rev CAGR, gross margin, market size ($M),
# market growth, our share, leader share (excluding us), NPS, warranty claims per 100 units, successor
PRODUCTS = [
    ("Electric Counterbalance 3-Wheel", "Counterbalance", "Maturity", 210, 0.03, 0.27, 1500, 0.04, 0.14, 0.18, 41, 3.1, ""),
    ("Electric Counterbalance 4-Wheel", "Counterbalance", "Maturity", 265, 0.05, 0.29, 2100, 0.05, 0.13, 0.16, 46, 2.6, ""),
    ("IC Engine Counterbalance (LPG)", "Counterbalance", "Decline", 120, -0.07, 0.21, 2600, -0.03, 0.05, 0.22, 28, 4.8, "Electric Counterbalance 4-Wheel"),
    ("Narrow-Aisle Reach Truck", "Warehouse", "Maturity", 310, 0.06, 0.32, 1200, 0.05, 0.26, 0.21, 55, 1.9, ""),
    ("Order Picker", "Warehouse", "Maturity", 185, 0.04, 0.30, 900, 0.04, 0.21, 0.24, 38, 3.4, ""),
    ("Very Narrow Aisle Turret Truck", "Warehouse", "Maturity", 95, 0.02, 0.34, 400, 0.03, 0.24, 0.20, 52, 2.0, ""),
    ("Walkie Pallet Jack", "Pallet", "Maturity", 140, 0.01, 0.19, 1300, 0.02, 0.11, 0.17, 33, 4.1, ""),
    ("Rider Pallet Truck", "Pallet", "Maturity", 160, 0.04, 0.25, 1000, 0.04, 0.16, 0.18, 44, 2.8, ""),
    ("Lead-Acid Battery Packs", "Energy", "Decline", 90, -0.05, 0.17, 1400, -0.04, 0.06, 0.20, 25, 5.2, "Lithium-Ion Battery Packs"),
    ("Lithium-Ion Battery Packs", "Energy", "Growth", 75, 0.28, 0.31, 1100, 0.17, 0.07, 0.15, 58, 1.4, ""),
    ("Fleet Telematics Subscription", "Software", "Growth", 38, 0.31, 0.62, 650, 0.14, 0.06, 0.12, 49, 0.6, ""),
    ("Autonomous Pallet Mover (AMR)", "Automation", "Introduction", 22, 0.55, 0.18, 900, 0.22, 0.02, 0.14, 36, 6.3, ""),
]
COLS = ["product","category","stage","rev_2026_m","rev_cagr_3y","gross_margin","market_size_m",
        "market_growth","share","leader_share","nps","warranty_per_100","successor"]

def build():
    OUT.mkdir(exist_ok=True)
    p = pd.DataFrame(PRODUCTS, columns=COLS)
    p.to_csv(OUT / "portfolio.csv", index=False)

    # quarterly history for product health monitoring (8 quarters)
    rng = np.random.default_rng(SEED)
    rows = []
    for _, r in p.iterrows():
        q_growth = (1 + r.rev_cagr_3y) ** 0.25 - 1
        base = r.rev_2026_m / 4 / (1 + q_growth) ** 7
        nps_drift = {"Decline": -1.2, "Introduction": 1.5, "Growth": 0.8}.get(r.stage, 0.0)
        if r["product"] == "Order Picker":
            nps_drift = -1.5            # aging model losing ground to a competitor launch
        for q in range(8):
            rows.append({
                "product": r["product"], "quarter": f"Q{q%4+1}-{2025+q//4}",
                "revenue_m": round(base * (1 + q_growth) ** q * rng.normal(1, 0.02), 2),
                "share": round(r.share + (q - 7) * (0.002 if r.rev_cagr_3y > r.market_growth else -0.002) + rng.normal(0, 0.002), 4),
                "nps": round(r.nps + (q - 7) * nps_drift + rng.normal(0, 0.8), 1),
                "warranty_per_100": round(max(0.2, r.warranty_per_100 + rng.normal(0, 0.25)), 2),
            })
    pd.DataFrame(rows).to_csv(OUT / "quarterly_health.csv", index=False)

    # simulated dealer price test for the Rider Pallet Truck (good / better / best)
    tiers = []
    for tier, base_price, base_units, unit_cost in [("Good", 9800, 2600, 7600), ("Better", 12400, 1900, 9000), ("Best", 15900, 800, 10900)]:
        for pct in np.arange(-0.10, 0.201, 0.05):
            price = base_price * (1 + pct)
            elasticity = {"Good": -3.0, "Better": -2.4, "Best": -1.8}[tier]
            units = base_units * (1 + elasticity * pct) * rng.normal(1, 0.01)
            tiers.append({"tier": tier, "price": round(price), "units": round(units), "unit_cost": unit_cost})
    pd.DataFrame(tiers).to_csv(OUT / "price_test.csv", index=False)

if __name__ == "__main__":
    build()
    print("Simulated data written to", OUT)

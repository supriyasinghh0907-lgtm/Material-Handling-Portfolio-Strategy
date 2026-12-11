"""5-year business case: lithium-ion conversion program to transition lead-acid battery customers.
All inputs are illustrative assumptions."""
import numpy as np

BASE = dict(units_y1=1200, unit_growth=0.25, price=14500, unit_cost=10300, upfront_capex=12.0e6,
            launch_opex=2.5e6, service_rev_per_unit=900, cannibalized_margin_per_unit=1400, discount=0.10)

def npv(inp=BASE):
    years = np.arange(1, 6)
    units = inp["units_y1"] * (1 + inp["unit_growth"]) ** (years - 1)
    margin = units * (inp["price"] - inp["unit_cost"] + inp["service_rev_per_unit"] - inp["cannibalized_margin_per_unit"])
    cash = margin.copy(); cash[0] -= inp["launch_opex"]
    flows = np.concatenate([[-inp["upfront_capex"]], cash])
    v = sum(f / (1 + inp["discount"]) ** t for t, f in enumerate(flows))
    cum = np.cumsum(flows); payback = next((t for t, c in enumerate(cum) if c >= 0), None)
    # interpolate payback in years
    if payback:
        payback = payback - 1 + (-cum[payback - 1]) / flows[payback]
    return round(v / 1e6, 2), round(payback, 1) if payback else None

def tornado(swing=0.2):
    keys = ["units_y1", "price", "unit_cost", "unit_growth", "cannibalized_margin_per_unit", "upfront_capex"]
    rows = []
    for k in keys:
        lo = dict(BASE, **{k: BASE[k] * (1 - swing)}); hi = dict(BASE, **{k: BASE[k] * (1 + swing)})
        rows.append((k, npv(lo)[0], npv(hi)[0]))
    return sorted(rows, key=lambda r: abs(r[2] - r[1]), reverse=True)

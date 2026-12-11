"""Good / better / best pricing from a simulated price test: fit linear demand per tier, pick the
gross-profit-maximizing price inside the tested range."""
import numpy as np, pandas as pd

def optimize(t: pd.DataFrame) -> pd.DataFrame:
    out = []
    for tier, g in t.groupby("tier", sort=False):
        b, a = np.polyfit(g.price, g.units, 1)             # units = a + b*price
        cost = g.unit_cost.iloc[0]
        grid = np.linspace(g.price.min(), g.price.max(), 200)
        units = a + b * grid
        gp = (grid - cost) * units
        i = gp.argmax()
        base = g.iloc[(g.price - g.price.median()).abs().argsort().iloc[0]]  # current list price row (0%)
        cur_price = g.price.iloc[2]; cur_units = a + b * cur_price
        out.append({"tier": tier, "current_price": int(cur_price), "recommended_price": int(round(grid[i], -1)),
                    "elasticity_at_current": round(b * cur_price / cur_units, 2),
                    "current_gp_m": round((cur_price - cost) * cur_units / 1e6, 2),
                    "recommended_gp_m": round(gp[i] / 1e6, 2)})
    r = pd.DataFrame(out)
    r["gp_lift_pct"] = ((r.recommended_gp_m / r.current_gp_m - 1) * 100).round(1)
    return r

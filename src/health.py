"""Red / amber / green product health from the last quarter vs the same quarter last year."""
import pandas as pd

def rag(h: pd.DataFrame) -> pd.DataFrame:
    last = h.groupby("product").tail(1).set_index("product")
    yoy = h.groupby("product").nth(3).set_index("product")
    d = pd.DataFrame({
        "rev_yoy_pct": ((last.revenue_m / yoy.revenue_m - 1) * 100).round(1),
        "share_change_pts": ((last.share - yoy.share) * 100).round(2),
        "nps": last.nps, "nps_change": (last.nps - yoy.nps).round(1),
        "warranty_per_100": last.warranty_per_100,
    })
    def status(r):
        reds = int(r.rev_yoy_pct < -3) + int(r.nps_change < -5) + int(r.warranty_per_100 > 4.5)
        ambers = int(r.rev_yoy_pct < 2) + int(r.share_change_pts < 0) + int(r.nps_change < -2)
        return "Red" if reds >= 1 else "Amber" if ambers >= 2 else "Green"
    d["status"] = d.apply(status, axis=1)
    return d

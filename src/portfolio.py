"""Score each product line and recommend Defend / Refresh / Grow / Transition / Exit."""
import pandas as pd, numpy as np

def scale(s):
    return (s - s.min()) / (s.max() - s.min())

def score(p: pd.DataFrame, h: pd.DataFrame) -> pd.DataFrame:
    p = p.copy()
    p["relative_share"] = p.share / p.leader_share
    # trend signals from the last 4 quarters vs the 4 before
    h = h.copy(); h["half"] = np.where(h.groupby("product").cumcount() < 4, "prior", "recent")
    t = h.groupby(["product", "half"])[["nps", "share"]].mean().unstack()
    p = p.merge(pd.DataFrame({
        "nps_trend": t[("nps", "recent")] - t[("nps", "prior")],
        "share_trend_pts": (t[("share", "recent")] - t[("share", "prior")]) * 100,
    }), left_on="product", right_index=True)

    # market attractiveness: growth 50%, margin 30%, size 20%
    p["attractiveness"] = (0.5 * scale(p.market_growth) + 0.3 * scale(p.gross_margin) + 0.2 * scale(p.market_size_m)).round(2)
    # competitive strength: relative share 50%, NPS 30%, quality 20%
    p["strength"] = (0.5 * scale(p.relative_share.clip(upper=1.5)) + 0.3 * scale(p.nps) + 0.2 * (1 - scale(p.warranty_per_100))).round(2)

    def decide(r):
        if r.successor and r.market_growth < 0:
            return "Transition", f"Market shrinking {r.market_growth:.0%}/yr; migrate customers to {r.successor}"
        if r.attractiveness < 0.35 and r.strength < 0.4 and r.gross_margin < 0.22:
            return "Exit", "Low growth, weak position and thin margin; source or partner instead"
        if r.attractiveness >= 0.45 and r.strength < 0.5:
            return "Grow", "Fast-growing market where we are under-indexed; invest to gain share"
        if r.nps_trend < -2.5 or (r.share_trend_pts < 0 and r.stage == "Maturity" and r.strength < 0.55):
            return "Refresh", "Customer sentiment or share slipping; update the platform"
        return "Defend", "Strong position in a stable market; protect share and margin"

    p[["action", "rationale"]] = p.apply(lambda r: pd.Series(decide(r)), axis=1)
    return p

def summarize(p):
    total = p.rev_2026_m.sum()
    by = p.groupby("action").rev_2026_m.sum().reindex(["Defend","Refresh","Grow","Transition","Exit"]).fillna(0)
    return {"total_rev_m": total, "rev_by_action_m": by.to_dict(),
            "share_by_action": (by / total).round(3).to_dict()}

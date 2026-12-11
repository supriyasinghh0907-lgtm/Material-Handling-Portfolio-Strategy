import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import generate_data, portfolio, pricing, business_case, health

D = Path(__file__).resolve().parents[1] / "data"

def load():
    generate_data.build()
    return pd.read_csv(D / "portfolio.csv").fillna({"successor": ""}), pd.read_csv(D / "quarterly_health.csv")

def test_every_product_gets_one_valid_action():
    p, h = load(); s = portfolio.score(p, h)
    assert len(s) == 12 and s.action.isin(["Defend", "Refresh", "Grow", "Transition", "Exit"]).all()

def test_declining_lines_with_successor_transition():
    p, h = load(); s = portfolio.score(p, h).set_index("product")
    assert s.loc["IC Engine Counterbalance (LPG)", "action"] == "Transition"
    assert s.loc["Lead-Acid Battery Packs", "action"] == "Transition"

def test_all_five_actions_used_and_revenue_reconciles():
    p, h = load(); s = portfolio.score(p, h); summ = portfolio.summarize(s)
    assert set(s.action) == {"Defend", "Refresh", "Grow", "Transition", "Exit"}
    assert abs(sum(summ["rev_by_action_m"].values()) - p.rev_2026_m.sum()) < 1e-6

def test_pricing_recommendation_inside_tested_range_and_not_worse():
    generate_data.build(); t = pd.read_csv(D / "price_test.csv"); r = pricing.optimize(t)
    for _, row in r.iterrows():
        g = t[t.tier == row.tier]
        assert g.price.min() <= row.recommended_price <= g.price.max()
        assert row.recommended_gp_m >= row.current_gp_m

def test_business_case_npv_moves_the_right_way():
    base, _ = business_case.npv()
    higher_cost = dict(business_case.BASE, unit_cost=business_case.BASE["unit_cost"] * 1.1)
    assert business_case.npv(higher_cost)[0] < base

def test_health_flags_declining_lead_acid_red():
    _, h = load(); assert health.rag(h).loc["Lead-Acid Battery Packs", "status"] == "Red"

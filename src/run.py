import json, sys
from pathlib import Path
import pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent))
import generate_data, portfolio, pricing, business_case, health

ROOT = Path(__file__).resolve().parents[1]; D, O = ROOT / "data", ROOT / "out"

def main():
    generate_data.build(); O.mkdir(exist_ok=True)
    p = pd.read_csv(D / "portfolio.csv").fillna({"successor": ""}); h = pd.read_csv(D / "quarterly_health.csv")
    s = portfolio.score(p, h)
    s.to_csv(O / "recommendations.csv", index=False)
    summ = portfolio.summarize(s)
    pr = pricing.optimize(pd.read_csv(D / "price_test.csv")); pr.to_csv(O / "pricing.csv", index=False)
    v, pb = business_case.npv(); tor = business_case.tornado()
    hr = health.rag(h); hr.to_csv(O / "health.csv")

    colors = {"Defend": "#1F3864", "Refresh": "#E69F00", "Grow": "#009E73", "Transition": "#56B4E9", "Exit": "#D55E00"}
    fig, ax = plt.subplots(figsize=(9, 6.5))
    for _, r in s.iterrows():
        ax.scatter(r.strength, r.attractiveness, s=r.rev_2026_m * 6, color=colors[r.action], alpha=.75, edgecolor="white")
        below = r["product"] in ("Order Picker",)
        ax.annotate(r["product"], (r.strength, r.attractiveness), fontsize=7.5, ha="center", va="top" if below else "bottom",
                    xytext=(0, -16 if below else 9), textcoords="offset points")
    for a, c in colors.items(): ax.scatter([], [], color=c, label=a, s=80)
    ax.axhline(.45, color="#bbb", lw=.8, ls="--"); ax.axvline(.5, color="#bbb", lw=.8, ls="--")
    ax.set_xlabel("Competitive strength (relative share, NPS, quality)"); ax.set_ylabel("Market attractiveness (growth, margin, size)")
    ax.set_title("Portfolio actions by product line (bubble = 2026 revenue, simulated data)")
    ax.legend(frameon=False, loc="lower right"); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(O / "portfolio_matrix.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4))
    for i, (k, lo, hi) in enumerate(reversed(tor)):
        ax.barh(i, hi - v, left=v, color="#1F3864"); ax.barh(i, lo - v, left=v, color="#E69F00")
    ax.set_yticks(range(len(tor))); ax.set_yticklabels([t[0].replace("_", " ") for t in reversed(tor)])
    ax.axvline(v, color="black", lw=.8); ax.set_xlabel("5-year NPV ($M), each input moved ±20%")
    ax.set_title(f"Lithium-ion conversion business case: base NPV ${v}M, payback {pb} years")
    ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig(O / "business_case_tornado.png", dpi=150); plt.close(fig)

    results = {"portfolio": summ, "actions": s.action.value_counts().to_dict(),
               "pricing": pr.to_dict("records"), "business_case": {"npv_m": v, "payback_years": pb, "tornado": tor},
               "health": hr.status.value_counts().to_dict()}
    (O / "results.json").write_text(json.dumps(results, indent=2, default=float))
    print(s[["product", "stage", "attractiveness", "strength", "nps_trend", "share_trend_pts", "action"]].to_string(index=False))
    print(json.dumps(results, indent=1, default=float))
    print(hr.to_string())

if __name__ == "__main__":
    main()

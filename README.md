# Material-Handling Product Portfolio Strategy

A product manager's portfolio review for a fictional forklift and warehouse-equipment maker
("Northline Lift"): 12 product lines scored on market attractiveness and competitive strength, a
**defend, refresh, grow, transition, or exit** recommendation for each, a good/better/best pricing
analysis, a 5-year business case for a lithium-ion transition program, and a red/amber/green
product health monitor.

> **All data is simulated.** Product lines, revenue, market sizes, NPS, warranty rates, price tests
> and business-case inputs are illustrative assumptions written in `src/generate_data.py` and
> `src/business_case.py`. They are not any real company's figures. The method is the point.

![Portfolio matrix](out/portfolio_matrix.png)

## Results (simulated)

| Question | Answer |
|---|---|
| Portfolio covered | 12 product lines, $1.71B revenue across counterbalance, warehouse, pallet, energy, software and automation |
| Recommendations | Defend 7 (67% of revenue), Transition 2 (12%), Refresh 1 (11%), Exit 1 (8%), Grow 1 (1%) |
| Transition | IC engine (LPG) trucks and lead-acid batteries: markets shrinking 3-4% a year, customers moved to electric and lithium-ion successors |
| Refresh | Order Picker: NPS down 5.7 points and share down 0.8 points in a year, so the platform needs an update before it loses dealers |
| Exit | Walkie Pallet Jack: lowest margin (19%), weak position and low growth, so source from a partner instead of building in house |
| Grow | Autonomous Pallet Mover: market growing 22% a year where we hold 2% share |
| Pricing (Rider Pallet Truck) | Good +5%, Better +8%, Best +13% raises tier gross profit **5.5%** ($16.2M to $17.1M) on simulated price-test demand |
| Business case (lithium-ion conversion) | 5-year NPV **$12.2M** at a 10% discount rate, payback 2.7 years; NPV turns negative if price falls about 12%, so price and unit cost are the biggest risks |
| Product health | 7 green, 2 amber (Order Picker, Walkie Pallet Jack), 3 red (LPG, lead-acid, AMR warranty claims at 6 per 100 units) |

![Business case sensitivity](out/business_case_tornado.png)

## How the recommendation works

1. **Market attractiveness** = 50% market growth + 30% gross margin + 20% market size (each scaled 0 to 1).
2. **Competitive strength** = 50% relative share (our share vs the leader's) + 30% NPS + 20% quality (fewer warranty claims).
3. **Trend signals** from 8 quarters of history: NPS change and share change, last 4 quarters vs the 4 before.
4. **Decision rules**, in order:
   - **Transition** if the market is shrinking and a successor product exists.
   - **Exit** if attractiveness < 0.35, strength < 0.40 and gross margin < 22%.
   - **Grow** if attractiveness ≥ 0.45 and strength < 0.50.
   - **Refresh** if NPS fell more than 2.5 points, or a mature line is losing share with middling strength.
   - **Defend** otherwise.

**Pricing:** fits linear demand to a simulated dealer price test per tier (prices -10% to +20%), then picks the
gross-profit-maximizing price inside the tested range. Elasticity at the current price is -3.0 (Good), -2.4 (Better), -1.7 (Best).

**Business case:** units, price, unit cost, service revenue, cannibalized lead-acid margin, capex and launch cost
over 5 years; tornado chart moves each input ±20%.

**Health monitor:** latest quarter vs the same quarter last year. Red if revenue fell more than 3%, NPS fell more than 5,
or warranty claims exceed 4.5 per 100 units; amber if two of (revenue growth under 2%, share loss, NPS down more than 2).

## Run it

```bash
pip install -r requirements.txt
python src/run.py          # writes data/, out/recommendations.csv, pricing.csv, health.csv, results.json, charts
python -m pytest -q        # 6 tests
```

## Files

| Path | What it does |
|---|---|
| `src/generate_data.py` | Simulated portfolio, 8 quarters of health data, price test |
| `src/portfolio.py` | Scoring and defend/refresh/grow/transition/exit rules |
| `src/pricing.py` | Good/better/best price optimization |
| `src/business_case.py` | NPV, payback, sensitivity |
| `src/health.py` | Red/amber/green product health |
| `MEMO.md` | One-page recommendation memo for leadership |
| `tests/` | Rule, pricing, business-case and health checks |

## Limitations

Simulated data; linear demand only holds near tested prices; scores weight factors by judgment, so the
weights should be agreed with Sales, Engineering and Finance before real decisions.

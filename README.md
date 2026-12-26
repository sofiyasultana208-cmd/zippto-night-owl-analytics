
# Zippto Night Owl Analytics

End-to-end data cleaning, unit economics, experiment readout, executive CFO memo, and interactive Power BI dashboard evaluating Zippto's night delivery launch (`00:00–03:59 IST`) and free-delivery experiment.

## Live Dashboard & Deliverables
- **Power BI Dashboard:** (https://zippto-night-owl-analytics-aeulc3jrvi98ygj45ppyyp.streamlit.app/?embed_options=show_toolbar,show_padding,show_footer,dark_theme,show_colored_line)
- **Power BI Source File:** `zippto_night_owl_dashboard.pbix`
- **CFO Memo & Report PDF:** (https://drive.google.com/file/d/1HN_6qdZethsqEwQ5KP8BEN-5R2LcjblX/view?usp=drive_link)
- **Analysis Notebook:** Google Colab / `.ipynb` pipeline

## Executive Summary (CFO Verdict)
- **Hold free delivery at night** and **keep night operations selectively** rather than scaling city-wide.
- Night orders earn **+₹48.71/order** before fixed store costs, but net **-₹21.52/order** after allocating **₹2,060,800** in fixed night store costs (`16 stores × 56 nights`).
- The free-delivery experiment drove an overall **+14.85% lift** in night orders per user (`p = 1.66e-10`), but **novelty decayed to zero** (**Week 1: +36.57% → Week 8: -0.03%**) while cutting night CM/user by **-30.96%** (`₹40.30` → `₹27.82`, `p = 5.50e-48`).

## Data Hygiene & Audit Fixes
- **Timestamps:** Standardized mixed UTC/IST timestamps into IST (`date_ist`, `hour_ist`, `hour_band`).
- **City Aliases:** Normalized inconsistent city labels (`BLR`, `Hyd`, etc.) into `city_clean`.
- **Deduplication:** Removed duplicate order records prior to aggregation.
- **Refund Suffix Bug:** Fixed the `order_id-R` refund suffix mismatch that initially caused refund rates to read `0%`.

## Unit Economics Snapshot (00–03 Night)
| Metric | Value | Notes |
| --- | --- | --- |
| Net Revenue / Order | ₹113.71 | Pre-cost order revenue |
| Rider Cost / Order | -₹58.00 | Direct fulfillment |
| Packaging / Order | -₹7.00 | Direct fulfillment |
| **Pre-Store CM / Order** | **+₹48.71** | Before fixed night store allocation |
| Fixed Night Store Allocation | -₹70.23 | ₹2,060,800 across 29,343 night orders |
| **Final Night CM / Order** | **-₹21.52** | Bengaluru `-₹1.77`, Mumbai `-₹9.41`, Gurugram `-₹50.65`, Hyderabad `-₹52.14` |

## Experiment Readout (SRM Passed: `p = 0.3389`)
- **Night Orders / User:** `0.6501` (Control) vs. `0.7467` (Free Delivery) → **+14.85%** (`p = 1.66e-10`)
- **Novelty Decay:** **+36.57%** (Week 1) → **-0.03%** (Week 8)
- **Conversion Rate:** **+1.67%** (`p = 0.377`, not significant)
- **AOV:** **+0.21%** (`p = 0.707`, not significant)
- **Night CM / User:** `₹40.30` (Control) vs. `₹27.82` (Free Delivery) → **-30.96%** (`p = 5.50e-48`)

## Power BI Dashboard Structure
1. **Executive Overview:** Global slicers (`city_clean`, `hour_band`, `week_since_launch`, `experiment_group`), 6 KPI cards, city/hour-band GMV & CM visuals, page navigator, and CFO takeaway.
2. **Unit Economics Drill-Down:** `city_clean → store_id → hour_band` matrix with conditional formatting, night cost bridge, and a **What-If Night Store Cost / Night** breakeven slider (`₹500–₹3,000`).
3. **Experiment:** Night-filtered weekly novelty-decay line chart, CM/AOV comparison charts, and statistical readout.

## Repository Contents
```text
├── README.md
├── zippto_night_owl_dashboard.pbix
├── zippto_night_owl_cfo_memo.pdf
├── notebooks/                # Colab cleaning, EDA, economics & experiment scripts
└── exports/                  # Cleaned extracts (if non-sensitive/allowed)

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_data():
    df = pd.read_csv("zippto_clean_orders_since_launch.csv")
    return df


df = load_data()

# Sidebar Filters
st.sidebar.title("Filters")
cities = st.sidebar.multiselect(
    "City", sorted(df["city_clean"].dropna().unique()), default=sorted(df["city_clean"].dropna().unique())
)
hour_bands = st.sidebar.multiselect(
    "Hour Band", sorted(df["hour_band"].dropna().unique()), default=sorted(df["hour_band"].dropna().unique())
)
weeks = st.sidebar.multiselect(
    "Week Since Launch",
    sorted(df["week_since_launch"].dropna().unique()),
    default=sorted(df["week_since_launch"].dropna().unique()),
)
groups = st.sidebar.multiselect(
    "Experiment Group",
    sorted(df["experiment_group"].dropna().unique()),
    default=sorted(df["experiment_group"].dropna().unique()),
)

filtered = df[
    df["city_clean"].isin(cities)
    & df["hour_band"].isin(hour_bands)
    & df["week_since_launch"].isin(weeks)
    & df["experiment_group"].isin(groups)
]

st.title("Zippto Night Owl Analytics Dashboard")
st.info(
    "**CFO Takeaway:** Night orders earn **+₹48.71/order** before fixed store costs, then drop to "
    "**-₹21.52/order** after ₹2.06M fixed night store costs (16 stores × 56 nights). "
    "Hold free delivery at night; focus night operations in **Bengaluru & Mumbai** only."
)

tab1, tab2, tab3 = st.tabs(
    ["Executive Overview", "Unit Economics Drill-Down", "Experiment & Novelty Decay"]
)

# ---------------------------------------------------------
# TAB 1: EXECUTIVE OVERVIEW
# ---------------------------------------------------------
with tab1:
    total_orders = filtered["order_id"].nunique()
    net_gmv = filtered["net_gmv_fixed"].sum() if "net_gmv_fixed" in filtered.columns else filtered["gmv"].sum()
    aov = filtered["gmv"].mean() if len(filtered) else 0
    cm_per_order = (
        filtered["cm_before_store"].sum() / total_orders if total_orders > 0 else 0
    )
    on_time_pct = filtered["is_on_time"].mean() * 100 if len(filtered) else 0
    cust_counts = filtered.groupby("customer_id")["order_id"].nunique()
    repeat_pct = (cust_counts >= 2).mean() * 100 if len(cust_counts) else 0

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Total Orders", f"{total_orders:,}")
    c2.metric("Net GMV", f"₹{net_gmv / 1e6:.2f}M")
    c3.metric("AOV", f"₹{aov:,.2f}")
    c4.metric("CM / Order (Pre-Store)", f"₹{cm_per_order:,.2f}")
    c5.metric("On-Time %", f"{on_time_pct:.1f}%")
    c6.metric("Repeat Rate %", f"{repeat_pct:.1f}%")

    col_left, col_right = st.columns(2)
    with col_left:
        gmv_city = (
            filtered.groupby(["city_clean", "hour_band"], as_index=False)["net_gmv_fixed"]
            .sum()
            if "net_gmv_fixed" in filtered.columns
            else filtered.groupby(["city_clean", "hour_band"], as_index=False)["gmv"].sum()
        )
        y_col = "net_gmv_fixed" if "net_gmv_fixed" in gmv_city.columns else "gmv"
        fig1 = px.bar(
            gmv_city,
            x=y_col,
            y="city_clean",
            color="hour_band",
            orientation="h",
            barmode="group",
            title="Net GMV by City & Hour Band",
            labels={y_col: "Net GMV (₹)", "city_clean": "City", "hour_band": "Hour Band"},
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col_right:
        cm_band = filtered.groupby("hour_band", as_index=False).agg(
            cm_sum=("cm_before_store", "sum"), orders=("order_id", "nunique")
        )
        cm_band["cm_per_order"] = cm_band["cm_sum"] / cm_band["orders"]
        fig2 = px.bar(
            cm_band,
            x="hour_band",
            y="cm_per_order",
            color="hour_band",
            title="Pre-Store CM per Order by Hour Band",
            labels={"hour_band": "Hour Band", "cm_per_order": "CM / Order (₹)"},
        )
        fig2.add_hline(y=0, line_dash="dash", line_color="red")
        st.plotly_chart(fig2, use_container_width=True)

# ---------------------------------------------------------
# TAB 2: UNIT ECONOMICS DRILL-DOWN + WHAT-IF SLIDER
# ---------------------------------------------------------
with tab2:
    st.subheader("What-If Night Store Cost Breakeven Simulator")
    night_cost_per_store = st.slider(
        "Night Store Cost per Store per Night (₹)",
        min_value=500,
        max_value=3000,
        value=2300,
        step=100,
    )

    night_df = filtered[filtered["hour_band"] == "00-03 Night"]
    night_orders = night_df["order_id"].nunique()
    fixed_cost = 16 * 56 * night_cost_per_store
    dynamic_cm = (
        (night_df["cm_before_store"].sum() - fixed_cost) / night_orders
        if night_orders > 0
        else 0
    )

    w1, w2, w3 = st.columns(3)
    w1.metric("Night Orders (00-03)", f"{night_orders:,}")
    w2.metric("Total Fixed Night Cost", f"₹{fixed_cost:,.0f}")
    w3.metric("Dynamic Night CM / Order", f"₹{dynamic_cm:,.2f}")

    st.subheader("City → Store → Hour Band Breakdown")
    drill = filtered.groupby(["city_clean", "store_id", "hour_band"], as_index=False).agg(
        total_orders=("order_id", "nunique"),
        aov=("gmv", "mean"),
        cm_sum=("cm_before_store", "sum"),
        on_time_pct=("is_on_time", "mean"),
        refund_sum=("refund_gmv_fixed", "sum"),
        gmv_sum=("gmv", "sum"),
    )
    drill["cm_per_order"] = drill["cm_sum"] / drill["total_orders"]
    drill["refund_rate_pct"] = (-drill["refund_sum"] / drill["gmv_sum"]) * 100
    drill["on_time_pct"] = drill["on_time_pct"] * 100

    st.dataframe(
        drill[
            [
                "city_clean",
                "store_id",
                "hour_band",
                "total_orders",
                "aov",
                "cm_per_order",
                "refund_rate_pct",
                "on_time_pct",
            ]
        ].round(2),
        use_container_width=True,
    )

# ---------------------------------------------------------
# TAB 3: EXPERIMENT & NOVELTY DECAY
# ---------------------------------------------------------
with tab3:
    st.subheader("Night Orders by Week: Free Delivery vs. Control (Novelty Decay)")
    exp_night = filtered[filtered["hour_band"] == "00-03 Night"]
    weekly = (
        exp_night.groupby(["week_since_launch", "experiment_group"], as_index=False)["order_id"]
        .nunique()
        .rename(columns={"order_id": "total_orders"})
    )
    fig3 = px.line(
        weekly,
        x="week_since_launch",
        y="total_orders",
        color="experiment_group",
        markers=True,
        title="Weekly Night Orders: Free Delivery vs. Control",
        labels={
            "week_since_launch": "Week Since Launch",
            "total_orders": "Total Orders",
            "experiment_group": "Group",
        },
    )
    st.plotly_chart(fig3, use_container_width=True)

    c_exp1, c_exp2 = st.columns(2)
    with c_exp1:
        cm_exp = exp_night.groupby("experiment_group", as_index=False).agg(
            cm_sum=("cm_before_store", "sum"), orders=("order_id", "nunique")
        )
        cm_exp["cm_per_order"] = cm_exp["cm_sum"] / cm_exp["orders"]
        fig4 = px.bar(
            cm_exp,
            x="experiment_group",
            y="cm_per_order",
            color="experiment_group",
            title="Avg Pre-Store CM per Order (00-03 Night)",
        )
        st.plotly_chart(fig4, use_container_width=True)

    with c_exp2:
        aov_exp = exp_night.groupby("experiment_group", as_index=False)["gmv"].mean()
        fig5 = px.bar(
            aov_exp,
            x="experiment_group",
            y="gmv",
            color="experiment_group",
            title="Avg Order Value (₹, 00-03 Night)",
        )
        st.plotly_chart(fig5, use_container_width=True)

    st.markdown(
        """
        **Experiment Readout (SRM Passed: `p = 0.3389`)**
        - **Night orders/user:** Control `0.6501` vs. Free Delivery `0.7467` (**+14.85% lift**, `p = 1.66e-10`)
        - **Novelty decay:** **Week 1 `+36.57%` → Week 8 `-0.03%`** (lift faded completely)
        - **Night CM/user:** Control `₹40.30` vs. Free Delivery `₹27.82` (**-30.96%**, `p = 5.50e-48`)
        - **Conversion:** `+1.67%` (`p = 0.377`, not significant) | **AOV:** `+0.21%` (`p = 0.707`, not significant)
        """
    )
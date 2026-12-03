import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Olist E-Commerce Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
)

@st.cache_data
def load_data():
    orders = pd.read_csv(
        "data/cleaned/orders_features.csv",
        parse_dates=["order_purchase_timestamp"],
    )
    customers = pd.read_csv("data/cleaned/customers_features.csv")
    sellers = pd.read_csv("data/cleaned/sellers_features.csv")
    hyp_results = pd.read_csv("data/cleaned/hypothesis_test_results.csv")
    return orders, customers, sellers, hyp_results

orders_df, customers_df, sellers_df, hyp_df = load_data()


st.sidebar.header("Dashboard Filters")

years = sorted(orders_df["purchase_year"].dropna().unique().astype(int).tolist())
selected_years = st.sidebar.multiselect("Purchase Year", years, default=years)

statuses = sorted(orders_df["order_status"].dropna().unique().tolist())
default_statuses = ["delivered"] if "delivered" in statuses else statuses
selected_statuses = st.sidebar.multiselect("Order Status", statuses, default=default_statuses)

states = sorted(orders_df["customer_state"].dropna().unique().tolist())
selected_states = st.sidebar.multiselect(
    "Customer State (leave empty for all)",
    options=states,
    default=[],
)

filtered_orders = orders_df[
    (orders_df["purchase_year"].isin(selected_years))
    & (orders_df["order_status"].isin(selected_statuses))
].copy()

if selected_states:
    filtered_orders = filtered_orders[filtered_orders["customer_state"].isin(selected_states)]


st.title("Olist Brazilian E-Commerce Analytics")
st.caption("End-to-end operational, financial, delivery, and customer satisfaction insights (2016–2018)")

if filtered_orders.empty:
    st.warning("No orders match the current filter selection. Adjust the sidebar filters to view data.")
    st.stop()

total_gmv = filtered_orders["total_order_value"].sum()
total_orders = filtered_orders["order_id"].nunique()
avg_order_val = filtered_orders["total_order_value"].mean()
avg_review = filtered_orders["review_score"].mean()

delivered_only = filtered_orders[filtered_orders["delivery_status"].isin(["On Time / Early", "Late"])]
on_time_rate = (
    (delivered_only["delivery_status"] == "On Time / Early").mean() * 100
    if not delivered_only.empty
    else 0.0
)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Gross Merchandise Value", f"R$ {total_gmv:,.0f}")
k2.metric("Total Orders", f"{total_orders:,}")
k3.metric("Avg Order Value", f"R$ {avg_order_val:,.2f}")
k4.metric("On-Time Delivery Rate", f"{on_time_rate:.1f}%")
k5.metric("Avg Review Score", f"{avg_review:.2f} / 5.0")

st.divider()


tab1, tab2, tab3, tab4 = st.tabs([
    "Revenue & Categories",
    "Delivery & Satisfaction",
    "Retention & Sellers",
    "Hypothesis Tests",
])

with tab1:
    col1, col2 = st.columns(2)

    with col1:
        monthly = (
            filtered_orders.groupby("purchase_year_month", as_index=False)
            .agg(gmv=("total_order_value", "sum"), orders=("order_id", "count"))
            .sort_values("purchase_year_month")
        )
        fig_trend = px.line(
            monthly,
            x="purchase_year_month",
            y="gmv",
            markers=True,
            title="Monthly GMV Trend (BRL)",
            labels={"purchase_year_month": "Month", "gmv": "GMV (BRL)"},
        )
        st.plotly_chart(fig_trend, width="stretch")

    with col2:
        top_cats = (
            filtered_orders[filtered_orders["primary_category"] != "unknown"]
            .groupby("primary_category", as_index=False)
            .agg(revenue=("total_product_price", "sum"))
            .sort_values("revenue", ascending=False)
            .head(10)
        )
        fig_cats = px.bar(
            top_cats.sort_values("revenue"),
            x="revenue",
            y="primary_category",
            orientation="h",
            title="Top 10 Product Categories by Revenue",
            labels={"revenue": "Product Revenue (BRL)", "primary_category": "Category"},
        )
        st.plotly_chart(fig_cats, width="stretch")

    pay_dist = (
        filtered_orders.groupby("primary_payment_type", as_index=False)
        .agg(orders=("order_id", "count"), total_value=("total_order_value", "sum"))
        .sort_values("orders", ascending=False)
    )
    fig_pay = px.bar(
        pay_dist,
        x="primary_payment_type",
        y="orders",
        color="primary_payment_type",
        title="Order Volume by Primary Payment Method",
        labels={"primary_payment_type": "Payment Type", "orders": "Order Count"},
    )
    st.plotly_chart(fig_pay, width="stretch")

with tab2:
    col1, col2 = st.columns(2)

    with col1:
        if not delivered_only.empty:
            timeliness_summary = (
                delivered_only.groupby("delivery_status", as_index=False)
                .agg(
                    orders=("order_id", "count"),
                    avg_score=("review_score", "mean"),
                    avg_days=("delivery_days", "mean"),
                )
            )
            fig_deliv = px.bar(
                timeliness_summary,
                x="delivery_status",
                y="avg_score",
                color="delivery_status",
                text=timeliness_summary["avg_score"].round(2),
                title="Average Review Score: On-Time vs. Late Delivery",
                labels={"delivery_status": "Delivery Status", "avg_score": "Avg Review Score"},
                range_y=[0, 5.2],
            )
            st.plotly_chart(fig_deliv, width="stretch")

    with col2:
        state_perf = (
            delivered_only.groupby("customer_state", as_index=False)
            .agg(
                orders=("order_id", "count"),
                avg_delivery_days=("delivery_days", "mean"),
                avg_review=("review_score", "mean"),
            )
            .sort_values("orders", ascending=False)
            .head(12)
        )
        fig_state = px.bar(
            state_perf.sort_values("avg_delivery_days"),
            x="avg_delivery_days",
            y="customer_state",
            orientation="h",
            color="avg_review",
            color_continuous_scale="RdYlGn",
            title="Avg Delivery Days & Rating (Top 12 States by Volume)",
            labels={
                "avg_delivery_days": "Avg Delivery Days",
                "customer_state": "State",
                "avg_review": "Avg Rating",
            },
        )
        st.plotly_chart(fig_state, width="stretch")

with tab3:
    col1, col2 = st.columns(2)

    with col1:
        seg_df = customers_df["customer_segment"].value_counts().reset_index()
        seg_df.columns = ["Segment", "Customers"]
        fig_seg = px.pie(
            seg_df,
            names="Segment",
            values="Customers",
            hole=0.45,
            title="Customer Retention Segments (Unique Customers)",
        )
        st.plotly_chart(fig_seg, width="stretch")

    with col2:
        min_orders = st.slider("Minimum Orders per Seller", min_value=10, max_value=200, value=30, step=10)
        top_sellers = (
            sellers_df[sellers_df["total_orders"] >= min_orders]
            .sort_values("total_revenue", ascending=False)
            .head(15)
        )
        st.subheader(f"Top Sellers (>= {min_orders} Orders)")
        st.dataframe(
            top_sellers[[
                "seller_id", "seller_city", "seller_state",
                "total_orders", "total_revenue", "late_delivery_rate_pct", "avg_review_score"
            ]].round(2),
            width="stretch",
            hide_index=True,
        )

with tab4:
    st.subheader("Statistical Hypothesis Testing Summary (Alpha = 0.05)")
    st.dataframe(hyp_df, width="stretch", hide_index=True)
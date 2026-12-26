
import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Tomato Ads | Restaurant Performance",
    page_icon="🍅",
    layout="wide"
)

st.title("🍅 Tomato Ads")
st.subheader("Restaurant Advertising Performance")
st.caption(
    "Understand how your Boost campaigns are performing "
    "and the business value they generate."
)

# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------
DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "database"
    / "tomato_ads_public.duckdb"
)


@st.cache_data
def load_data():

    con = duckdb.connect(str(DB_PATH), read_only=True)

    restaurants = con.execute("""
        SELECT
            restaurant_id,
            restaurant_name,
            city,
            cuisine
        FROM dim_restaurants
        ORDER BY restaurant_name
    """).fetchdf()

    clicks = con.execute("""
        SELECT
            click_id,
            restaurant_id,
            campaign_id,
            click_timestamp,
            cost_inr,
            platform
        FROM fact_ad_clicks
    """).fetchdf()

    impressions = con.execute("""
        SELECT
            cp.restaurant_id,
            i.campaign_id,
            i.impression_date,
            i.impressions,
            i.viewable_impressions
        FROM fact_ad_impressions i
        INNER JOIN dim_campaigns cp
            ON i.campaign_id = cp.campaign_id
    """).fetchdf()

    attributed = con.execute("""
        SELECT
            restaurant_id,
            campaign_id,
            click_id,
            order_id,
            click_ts,
            order_ts,
            items_value_inr,
            status
        FROM fact_attributed_orders
    """).fetchdf()

    con.close()

    clicks["click_timestamp"] = pd.to_datetime(
        clicks["click_timestamp"]
    )

    impressions["impression_date"] = pd.to_datetime(
        impressions["impression_date"]
    )

    attributed["click_ts"] = pd.to_datetime(
        attributed["click_ts"]
    )

    return restaurants, clicks, impressions, attributed


restaurants, clicks, impressions, attributed = load_data()

# --------------------------------------------------
# RESTAURANT SELECTION
# --------------------------------------------------
st.sidebar.header("Restaurant Selection")

restaurant_options = restaurants[
    ["restaurant_id", "restaurant_name", "city"]
].copy()

restaurant_options["display_name"] = (
    restaurant_options["restaurant_name"]
    + " | "
    + restaurant_options["city"]
    + " | "
    + restaurant_options["restaurant_id"]
)

selected_restaurant = st.sidebar.selectbox(
    "Choose your restaurant",
    restaurant_options["restaurant_id"].tolist(),
    format_func=lambda x: restaurant_options.loc[
        restaurant_options["restaurant_id"] == x,
        "display_name"
    ].iloc[0]
)

restaurant_info = restaurants[
    restaurants["restaurant_id"] == selected_restaurant
].iloc[0]

st.markdown(
    f"### {restaurant_info['restaurant_name']}"
)

st.caption(
    f"City: {restaurant_info['city']} | "
    f"Cuisine: {restaurant_info['cuisine']}"
)

# --------------------------------------------------
# DATE FILTER
# --------------------------------------------------
st.sidebar.header("Date Filter")

restaurant_clicks = clicks[
    clicks["restaurant_id"] == selected_restaurant
].copy()

if restaurant_clicks.empty:
    st.warning("No eligible ad clicks found for this restaurant.")
    st.stop()

min_date = restaurant_clicks["click_timestamp"].min().date()
max_date = restaurant_clicks["click_timestamp"].max().date()

date_range = st.sidebar.date_input(
    "Select campaign period",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) != 2:
    st.info("Please select both a start and end date.")
    st.stop()

start_date, end_date = date_range

# --------------------------------------------------
# FILTER RESTAURANT DATA
# --------------------------------------------------
filtered_clicks = restaurant_clicks[
    (restaurant_clicks["click_timestamp"].dt.date >= start_date)
    & (restaurant_clicks["click_timestamp"].dt.date <= end_date)
].copy()

filtered_impressions = impressions[
    (impressions["restaurant_id"] == selected_restaurant)
    & (impressions["impression_date"].dt.date >= start_date)
    & (impressions["impression_date"].dt.date <= end_date)
].copy()

filtered_attributed = attributed[
    (attributed["restaurant_id"] == selected_restaurant)
    & (attributed["click_ts"].dt.date >= start_date)
    & (attributed["click_ts"].dt.date <= end_date)
    & (attributed["status"] == "delivered")
].copy()

# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------
total_spend = filtered_clicks["cost_inr"].sum()

total_clicks = filtered_clicks["click_id"].nunique()

total_impressions = filtered_impressions["impressions"].sum()

ctr = (
    total_clicks / total_impressions * 100
    if total_impressions > 0 else 0
)

attributed_orders = filtered_attributed["order_id"].nunique()

attributed_revenue = filtered_attributed[
    "items_value_inr"
].sum()

roas = (
    attributed_revenue / total_spend
    if total_spend > 0 else 0
)

# --------------------------------------------------
# KPI DISPLAY
# --------------------------------------------------
st.markdown("### Your Advertising Performance")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Advertising Spend",
    f"₹{total_spend:,.2f}"
)

col2.metric(
    "Ad Clicks",
    f"{total_clicks:,}"
)

col3.metric(
    "Impressions",
    f"{total_impressions:,}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Click-Through Rate",
    f"{ctr:.2f}%"
)

col5.metric(
    "Delivered Attributed Orders",
    f"{attributed_orders:,}"
)

col6.metric(
    "Attributed Revenue",
    f"₹{attributed_revenue:,.2f}"
)

st.metric(
    "Attributed ROAS",
    f"{roas:.2f}x"
)

st.divider()

# --------------------------------------------------
# DAILY ADVERTISING SPEND
# --------------------------------------------------
st.markdown("### Daily Advertising Spend")

if not filtered_clicks.empty:

    daily_spend = (
        filtered_clicks
        .assign(
            date=filtered_clicks["click_timestamp"].dt.date
        )
        .groupby("date", as_index=False)["cost_inr"]
        .sum()
    )

    fig_spend = px.line(
        daily_spend,
        x="date",
        y="cost_inr",
        markers=True,
        title="Your Daily Boost Spend",
        labels={
            "date": "Date",
            "cost_inr": "Advertising Spend (₹)"
        }
    )

    st.plotly_chart(
        fig_spend,
        width="stretch"
    )

# --------------------------------------------------
# DAILY ATTRIBUTED REVENUE
# --------------------------------------------------
st.markdown("### Daily Attributed Revenue")

if not filtered_attributed.empty:

    daily_revenue = (
        filtered_attributed
        .assign(
            date=filtered_attributed["click_ts"].dt.date
        )
        .groupby("date", as_index=False)
        .agg(
            revenue=("items_value_inr", "sum"),
            orders=("order_id", "nunique")
        )
    )

    fig_revenue = px.bar(
        daily_revenue,
        x="date",
        y="revenue",
        title="Daily Revenue from Attributed Delivered Orders",
        labels={
            "date": "Date",
            "revenue": "Attributed Revenue (₹)"
        }
    )

    st.plotly_chart(
        fig_revenue,
        width="stretch"
    )

# --------------------------------------------------
# CAMPAIGN PERFORMANCE
# --------------------------------------------------
st.markdown("### Your Campaign Performance")

campaign_spend = (
    filtered_clicks
    .groupby("campaign_id", as_index=False)
    .agg(
        ad_spend=("cost_inr", "sum"),
        clicks=("click_id", "nunique")
    )
)

campaign_revenue = (
    filtered_attributed
    .groupby("campaign_id", as_index=False)
    .agg(
        attributed_orders=("order_id", "nunique"),
        attributed_revenue=("items_value_inr", "sum")
    )
)

campaign_summary = campaign_spend.merge(
    campaign_revenue,
    on="campaign_id",
    how="left"
)

campaign_summary[
    ["attributed_orders", "attributed_revenue"]
] = campaign_summary[
    ["attributed_orders", "attributed_revenue"]
].fillna(0)

campaign_summary["roas"] = (
    campaign_summary["attributed_revenue"]
    / campaign_summary["ad_spend"].replace(0, pd.NA)
).fillna(0)

campaign_summary = campaign_summary.rename(
    columns={
        "campaign_id": "Campaign ID",
        "ad_spend": "Advertising Spend (₹)",
        "clicks": "Clicks",
        "attributed_orders": "Attributed Orders",
        "attributed_revenue": "Attributed Revenue (₹)",
        "roas": "Attributed ROAS"
    }
)

st.dataframe(
    campaign_summary.style.format({
        "Advertising Spend (₹)": "₹{:,.2f}",
        "Attributed Revenue (₹)": "₹{:,.2f}",
        "Attributed ROAS": "{:.2f}x",
        "Clicks": "{:,.0f}",
        "Attributed Orders": "{:,.0f}"
    }),
    width="stretch",
    hide_index=True
)

st.divider()

st.caption(
    "Data source: Tomato Ads analytical database. "
    "Attributed revenue includes delivered orders only and uses "
    "items_value_inr. Attribution uses a 7-day last-click window. "
    "Attributed ROAS is not incremental ROAS. "
    "This is a public demonstration dashboard using challenge data."
)

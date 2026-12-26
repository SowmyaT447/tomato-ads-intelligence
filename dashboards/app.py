
import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Tomato Ads | Ads Intelligence",
    page_icon="🍅",
    layout="wide"
)

st.title("🍅 Tomato Ads Intelligence")
st.subheader("Ads Team Performance Dashboard")

st.caption(
    "Campaign performance | Spend | Clicks | Impressions | "
    "CTR | Attributed Revenue | ROAS"
)

# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------
DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "database"
    / "tomato_ads_public.duckdb"
)


@st.cache_data
def load_data():

    con = duckdb.connect(str(DB_PATH), read_only=True)

    clicks = con.execute("""
        SELECT
            c.click_id,
            c.restaurant_id,
            c.campaign_id,
            c.click_timestamp,
            c.cost_inr,
            c.platform,
            r.restaurant_name,
            r.city,
            r.cuisine,
            cp.objective
        FROM fact_ad_clicks c
        LEFT JOIN dim_restaurants r
            ON c.restaurant_id = r.restaurant_id
        LEFT JOIN dim_campaigns cp
            ON c.campaign_id = cp.campaign_id
    """).fetchdf()

    impressions = con.execute("""
        SELECT
            i.campaign_id,
            i.impression_date,
            i.impressions,
            i.viewable_impressions,
            r.city,
            r.cuisine,
            r.restaurant_name
        FROM fact_ad_impressions i
        LEFT JOIN dim_campaigns cp
            ON i.campaign_id = cp.campaign_id
        LEFT JOIN dim_restaurants r
            ON cp.restaurant_id = r.restaurant_id
    """).fetchdf()

    attributed = con.execute("""
    SELECT
        a.click_id,
        a.campaign_id,
        a.restaurant_id,
        r.city AS city,
        a.order_id,
        a.click_ts,
        a.order_ts,
        a.items_value_inr,
        a.status,
        r.cuisine
    FROM fact_attributed_orders a
    LEFT JOIN dim_restaurants r
        ON a.restaurant_id = r.restaurant_id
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

    attributed["order_ts"] = pd.to_datetime(
        attributed["order_ts"]
    )

    return clicks, impressions, attributed


clicks, impressions, attributed = load_data()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------
st.sidebar.header("Dashboard Filters")

min_date = min(
    clicks["click_timestamp"].min().date(),
    impressions["impression_date"].min().date()
)

max_date = max(
    clicks["click_timestamp"].max().date(),
    impressions["impression_date"].max().date()
)

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range

city_options = sorted(
    clicks["city"].dropna().unique().tolist()
)

selected_cities = st.sidebar.multiselect(
    "Select cities",
    city_options,
    default=city_options
)

cuisine_options = sorted(
    clicks["cuisine"].dropna().unique().tolist()
)

selected_cuisines = st.sidebar.multiselect(
    "Select cuisines",
    cuisine_options,
    default=cuisine_options
)

# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------
filtered_clicks = clicks[
    (clicks["click_timestamp"].dt.date >= start_date)
    & (clicks["click_timestamp"].dt.date <= end_date)
    & (clicks["city"].isin(selected_cities))
    & (clicks["cuisine"].isin(selected_cuisines))
].copy()

filtered_impressions = impressions[
    (impressions["impression_date"].dt.date >= start_date)
    & (impressions["impression_date"].dt.date <= end_date)
    & (impressions["city"].isin(selected_cities))
    & (impressions["cuisine"].isin(selected_cuisines))
].copy()

filtered_attributed = attributed[
    (attributed["click_ts"].dt.date >= start_date)
    & (attributed["click_ts"].dt.date <= end_date)
    & (attributed["city"].isin(selected_cities))
    & (attributed["cuisine"].isin(selected_cuisines))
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

delivered_attributed = filtered_attributed[
    filtered_attributed["status"] == "delivered"
].copy()

attributed_orders = delivered_attributed["order_id"].nunique()

attributed_revenue = delivered_attributed[
    "items_value_inr"
].sum()

roas = (
    attributed_revenue / total_spend
    if total_spend > 0 else 0
)

# --------------------------------------------------
# KPI DISPLAY
# --------------------------------------------------
st.markdown("### Campaign Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Ad Spend",
    f"₹{total_spend:,.2f}"
)

col2.metric(
    "Total Impressions",
    f"{total_impressions:,.0f}"
)

col3.metric(
    "Total Clicks",
    f"{total_clicks:,.0f}"
)

col4.metric(
    "Click-Through Rate",
    f"{ctr:.2f}%"
)

st.markdown("### Attributed Business Performance")

col5, col6, col7 = st.columns(3)

col5.metric(
    "Delivered Attributed Orders",
    f"{attributed_orders:,}"
)

col6.metric(
    "Attributed Revenue",
    f"₹{attributed_revenue:,.2f}"
)

col7.metric(
    "Attributed ROAS",
    f"{roas:.2f}x"
)

st.divider()

# --------------------------------------------------
# DAILY SPEND TREND
# --------------------------------------------------
st.markdown("### Advertising Spend Trend")

daily_spend = (
    filtered_clicks
    .assign(
        date=filtered_clicks["click_timestamp"].dt.date
    )
    .groupby("date", as_index=False)["cost_inr"]
    .sum()
)

if not daily_spend.empty:
    fig = px.line(
        daily_spend,
        x="date",
        y="cost_inr",
        markers=True,
        title="Daily Advertising Spend",
        labels={
            "date": "Date",
            "cost_inr": "Ad Spend (₹)"
        }
    )

    st.plotly_chart(fig, width="stretch")

# --------------------------------------------------
# CITY AND CUISINE PERFORMANCE
# --------------------------------------------------
left, right = st.columns(2)

with left:
    st.markdown("### City-wise Ad Spend")

    city_data = (
        filtered_clicks
        .groupby("city", as_index=False)
        .agg(
            ad_spend=("cost_inr", "sum"),
            clicks=("click_id", "nunique")
        )
        .sort_values("ad_spend", ascending=False)
    )

    fig_city = px.bar(
        city_data,
        x="city",
        y="ad_spend",
        title="Advertising Spend by City",
        labels={
            "city": "City",
            "ad_spend": "Ad Spend (₹)"
        }
    )

    st.plotly_chart(fig_city, width="stretch")

with right:
    st.markdown("### Cuisine-wise Ad Spend")

    cuisine_data = (
        filtered_clicks
        .groupby("cuisine", as_index=False)
        .agg(
            ad_spend=("cost_inr", "sum"),
            clicks=("click_id", "nunique")
        )
        .sort_values("ad_spend", ascending=False)
    )

    fig_cuisine = px.bar(
        cuisine_data,
        x="cuisine",
        y="ad_spend",
        title="Advertising Spend by Cuisine",
        labels={
            "cuisine": "Cuisine",
            "ad_spend": "Ad Spend (₹)"
        }
    )

    st.plotly_chart(fig_cuisine, width="stretch")

# --------------------------------------------------
# TOP CAMPAIGNS WITH ROAS
# --------------------------------------------------
st.markdown("### Top 10 Campaigns by Advertising Spend")

campaign_spend = (
    filtered_clicks
    .groupby(
        ["campaign_id", "restaurant_name", "city"],
        as_index=False
    )
    .agg(
        ad_spend=("cost_inr", "sum"),
        total_clicks=("click_id", "nunique")
    )
)

campaign_revenue = (
    delivered_attributed
    .groupby("campaign_id", as_index=False)
    .agg(
        attributed_orders=("order_id", "nunique"),
        attributed_revenue=("items_value_inr", "sum")
    )
)

campaign_data = campaign_spend.merge(
    campaign_revenue,
    on="campaign_id",
    how="left"
)

campaign_data["attributed_orders"] = (
    campaign_data["attributed_orders"].fillna(0)
)

campaign_data["attributed_revenue"] = (
    campaign_data["attributed_revenue"].fillna(0)
)

campaign_data["roas"] = (
    campaign_data["attributed_revenue"]
    / campaign_data["ad_spend"].replace(0, pd.NA)
).fillna(0)

campaign_data = campaign_data.sort_values(
    "ad_spend",
    ascending=False
).head(10)

campaign_data = campaign_data.rename(
    columns={
        "campaign_id": "Campaign ID",
        "restaurant_name": "Restaurant",
        "city": "City",
        "ad_spend": "Ad Spend (₹)",
        "total_clicks": "Clicks",
        "attributed_orders": "Attributed Orders",
        "attributed_revenue": "Attributed Revenue (₹)",
        "roas": "ROAS"
    }
)

st.dataframe(
    campaign_data.style.format({
        "Ad Spend (₹)": "₹{:,.2f}",
        "Attributed Revenue (₹)": "₹{:,.2f}",
        "ROAS": "{:.2f}x",
        "Clicks": "{:,.0f}",
        "Attributed Orders": "{:,.0f}"
    }),
    width="stretch",
    hide_index=True
)

st.divider()

st.caption(
    "Data source: Tomato Ads DuckDB analytical database. "
    "CTR = eligible clicks / impressions. "
    "Attributed revenue includes delivered orders only and uses "
    "items_value_inr. ROAS = delivered attributed revenue / "
    "eligible advertising spend. Attribution uses a 7-day "
    "last-click window. Attributed ROAS is not incremental ROAS."
)

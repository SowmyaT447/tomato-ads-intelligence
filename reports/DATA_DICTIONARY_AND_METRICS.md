# Data Dictionary and Metric Definitions

## Scope and conventions
Currency is INR. Unless otherwise stated, GMV and attributed revenue use delivered-order item value only; delivery fees are excluded and discounts are not subtracted. Project-relative Week 1 begins Monday 6 April 2026. Project Week 21 is 24–30 August 2026 and is not ISO week 21.

## Core model dictionary

| Model | Grain | Key fields | Purpose |
|---|---|---|---|
| dim_restaurants | One row per restaurant | restaurant_id (PK), restaurant_name, city, cuisine | Restaurant attributes and city/cuisine slicing |
| dim_campaigns | One row per campaign | campaign_id (PK), restaurant_id (FK), start_date, end_date, cpc_bid_inr, daily_budget_inr | Boost campaign metadata |
| dim_calendar | One row per calendar date | calendar_date (PK), year, month, quarter, iso_week | Date attributes |
| fact_orders | One cleaned row per order_id | order_id (PK), restaurant_id (FK), order_timestamp, status, items_value_inr | Delivered GMV and order outcomes |
| fact_ad_clicks | One row per eligible click | click_id, restaurant_id, campaign_id, click_timestamp, cost_inr | Campaign-date eligible clicks and spend |
| raw_ad_clicks | One row per recorded click | click_id, restaurant_id, campaign_id, click_ts, cost_inr | Raw click and spend reporting |
| fact_ad_impressions | Campaign-date grain | campaign_id, impression_date, impressions | Impression and CTR denominator |
| fact_sessions | City-date-platform-app-version grain | city, session_date, platform, app_version, sessions | Traffic and conversion decomposition |
| fact_attributed_orders | One attributed order-click match | click_id, order_id, restaurant_id, order_ts, status, items_value_inr | Seven-day last-click attribution |
| fact_attributed_orders_24h | One attributed order-click match | click_id, order_id, restaurant_id, order_ts, status, items_value_inr | 24-hour last-click attribution |
| fact_city_calendar | City-date grain | city, calendar_date, rain_mm, is_festival | Weather and festival context |

## Metric definitions

| Metric | Definition | Denominator / scope |
|---|---|---|
| CTR | Distinct eligible clicks ÷ served impressions × 100 | Eligible clicks and campaign impressions |
| Click conversion rate (24h) | Distinct eligible clicks with at least one delivered order attributed within 24 hours ÷ distinct eligible clicks × 100 | Click-level, not order-level |
| Attributed revenue (24h / 7d) | Sum of items_value_inr for delivered orders attributed within the specified window | Delivered orders only |
| Attributed ROAS (24h) | 24h attributed delivered item revenue ÷ raw ad spend | Raw clicks, including out-of-campaign clicks |
| Attributed ROAS (7d) | 7d attributed delivered item revenue ÷ eligible ad spend in the sensitivity analysis | Eligible clicks only; do not compare directly with 24h definition |
| Incremental orders | Difference between treatment and counterfactual delivered orders attributable to treatment, estimated by a valid causal design | Must be estimated from an order-outcome experiment/causal model |
| Incremental ROAS | Incremental revenue ÷ incremental ad spend | Requires a defensible causal incremental-revenue estimate |
| GMV | Sum of items_value_inr for delivered orders | All delivered orders, attributed and unattributed |
| AOV | Delivered item GMV ÷ delivered order count | Delivered orders |

## Spec ambiguity decisions
1. Revenue uses item value only; delivery fee excluded and discount not subtracted.
2. Delivered orders only contribute to attributed revenue and ROAS.
3. M2 benchmark uses 24-hour attribution and raw ad spend for its sales-measured ROAS.
4. Seven-day attribution is reported separately as a sensitivity view and must retain its explicitly stated spend denominator.
5. CTR uses eligible clicks divided by served impressions.
6. Click conversion is a click-level metric: distinct converting click IDs divided by eligible click IDs, not order count divided by click count.
7. Raw spend includes recorded clicks outside campaign dates; eligible spend excludes them.
8. Attributed ROAS is not incremental ROAS. The current city-level DiD is statistically inconclusive and does not identify a reliable incremental order count or incremental ROAS.

## Data-quality expectations
The SQL checks in `sql/04_data_quality_tests.sql` cover uniqueness of order, restaurant and campaign IDs; valid order-to-restaurant, click-to-campaign and campaign-to-restaurant references; and non-negative order item values. These checks are query-based and should be run against the built analytical models. A full not-null assertion for every primary/foreign key is not currently included; add explicit null-count checks before claiming complete dbt-style test coverage.

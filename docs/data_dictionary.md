# Data Dictionary and Metric Definitions

## Scope and modelling conventions
Currency is INR. Dates use the dataset calendar (6 April–4 October 2026). Project-relative Week 1 begins Monday 6 April 2026; project Week 21 is 24–30 August 2026. City aliases are standardized to Bengaluru, Mumbai, Kolkata and Delhi. Order facts are deduplicated by `order_id`; the selected record prefers a non-null customer ID and then the earliest order timestamp.

## Core tables

| Table | Grain | Primary/business key | Important columns |
|---|---|---|---|
| `dim_restaurants` | One row per restaurant | `restaurant_id` | restaurant_name, city, cuisine, rating, avg_item_price, onboarded_date |
| `dim_campaigns` | One row per campaign | `campaign_id` | restaurant_id, start_date, end_date, cpc_bid_inr, daily_budget_inr, objective |
| `dim_calendar` | One row per calendar date | `calendar_date` | year, month, quarter, iso_week, day_name, day_of_week |
| `fact_orders` | One deduplicated order attempt | `order_id` | restaurant_id, city, order_timestamp, platform, app_version, payment_method, items_value_inr, delivery_fee_inr, discount_inr, status |
| `fact_ad_clicks` | One eligible ad click | `click_id` | restaurant_id, campaign_id, click_timestamp, cost_inr, platform |
| `raw_ad_clicks` | One recorded ad click, including out-of-campaign clicks | `click_id` | restaurant_id, campaign_id, click_ts, cost_inr, platform |
| `fact_ad_impressions` | Campaign-day | `campaign_id + impression_date` | impressions, viewable_impressions |
| `fact_sessions` | City-date-platform-app version | Composite | city, session_date, platform, app_version, sessions |
| `fact_attributed_orders` | One click-order attribution under 7-day rule | `order_id` (attributed order) | click_id, restaurant_id, click_ts, order_id, order_ts, items_value_inr, status |
| `fact_attributed_orders_24h` | One click-order attribution under 24-hour rule | `order_id` (attributed order) | click_id, restaurant_id, click_ts, order_id, order_ts, items_value_inr, status |
| `fact_city_calendar` | City-date | `city + calendar_date` | rain_mm, is_festival, festival_name |

## Column definitions
- `restaurant_id`, `campaign_id`, `click_id`, `order_id`: business identifiers; not measures.
- `click_timestamp` / `click_ts`: timestamp of the ad click.
- `cost_inr`: recorded cost for a click in INR.
- `impressions`: served ad impressions; `viewable_impressions` is the viewable subset.
- `items_value_inr`: item subtotal in INR; used as GMV/revenue headline basis.
- `delivery_fee_inr`: delivery fee; excluded from headline GMV and attributed revenue.
- `discount_inr`: discount; not subtracted from the headline item-value metric.
- `status`: one of delivered, cancelled, payment_failed.
- `sessions`: recorded sessions at city/date/platform/app-version grain.
- `app_version` and `payment_method`: diagnostic segmentation dimensions.

## Metric definitions and ambiguity decisions

| Metric | Definition | Important choice |
|---|---|---|
| CTR | distinct eligible clicks / served impressions × 100 | Eligible clicks are clicks within campaign dates; denominator is served impressions. M2 benchmark query separately reports raw-click CTR where explicitly defined. |
| Click conversion rate | distinct converting clicks / distinct eligible clicks × 100 | A converting click has at least one delivered attributed order. Default M2 window is 24 hours. |
| Attributed revenue | sum of `items_value_inr` for delivered attributed orders | Excludes delivery fee and does not subtract discount. |
| Attributed ROAS | attributed delivered revenue / ad spend | Label attribution window and spend basis every time. M2 24-hour result uses raw spend; 7-day sensitivity uses eligible spend in its dedicated analysis. |
| Incremental ROAS | estimated incremental delivered GMV / early-city post-period ad spend | The observational DiD point estimate is 0.48x, with a 95% CI of −0.30x to +1.26x. The interval includes zero; this is an uncertain point estimate, not proof of positive causal return. |
| GMV | sum of `items_value_inr` for delivered orders | Includes attributed and unattributed delivered orders; excludes delivery fee. |
| AOV | delivered item GMV / delivered order count | Descriptive unless a causal design is used. |

## Relationship map
- `fact_orders.restaurant_id → dim_restaurants.restaurant_id`
- `dim_campaigns.restaurant_id → dim_restaurants.restaurant_id`
- `fact_ad_clicks.restaurant_id → dim_restaurants.restaurant_id`
- `fact_ad_clicks.campaign_id → dim_campaigns.campaign_id`
- `raw_ad_clicks.restaurant_id → dim_restaurants.restaurant_id`
- `fact_attributed_orders.restaurant_id → dim_restaurants.restaurant_id`
- `fact_attributed_orders_24h.restaurant_id → dim_restaurants.restaurant_id`
- `fact_city_calendar.calendar_date → dim_calendar.calendar_date`

## Data quality expectations
Identifiers must be non-null and unique at the declared dimension/fact grain. Fact foreign keys must resolve to their dimensions. Measures such as item value and click cost should be non-negative unless an explicitly documented adjustment is present. See `sql/04_data_quality_tests.sql` and `sql/05_required_not_null_tests.sql`.

## Caveats
This dictionary describes the project’s analytical contract, not a guarantee that every upstream source row is complete. The public demonstration database uses surrogate identifiers but still contains event-level and business-level detail; it is not certified fully anonymized.

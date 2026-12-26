# Metric and Data Decisions

## 1. Source integrity

- Original supplied CSV files are retained under `data/raw/`.
- Cleaning and transformations are performed separately under `data/processed/` and in DuckDB models.
- Duplicate records are quantified and investigated before removal.
- All monetary values are in Indian Rupees (INR).

## 2. Data quality and cleaning decisions

### Orders

- Original rows: 813,135.
- Exact duplicate rows removed: 1,195.
- Repeated order IDs were investigated. Five conflicting duplicate groups were resolved using the available record information.
- Final cleaned order rows: 811,935.
- Final unique order IDs: 811,935.
- Remaining missing customer IDs: 397.
- Customer IDs were recovered from matching duplicate records where possible.
- Bangalore was normalised to Bengaluru.

### Calendar

- Missing `festival_name` values on non-festival dates are treated as expected when `is_festival` is false.
- Calendar coverage was validated at the city-date level.

### Relationship validation

- Restaurant, campaign and click identifiers were checked for uniqueness and referential consistency.
- No restaurant mismatch was found between clicks and their associated campaigns.

## 3. Metric definitions

| Metric | Final definition |
|---|---|
| GMV | Sum of `items_value_inr` for delivered orders |
| Ad spend | Sum of eligible ad-click cost (`cost_inr`) |
| CTR | Eligible clicks / served impressions |
| Attributed orders | Orders matched to an eligible ad click within 7 days |
| Attributed revenue | Sum of item value for delivered attributed orders |
| Attributed ROAS | Delivered attributed revenue / eligible ad spend |
| Conversion rate | Distinct eligible clicks associated with at least one attributed order / eligible clicks |
| AOV | Delivered GMV / delivered order count |

## 4. Revenue basis

Three revenue definitions were compared:

1. Item value only.
2. Item value plus delivery fee.
3. Item value plus delivery fee minus discount.

The selected GMV and attributed revenue basis is `items_value_inr` for delivered orders.

This provides a consistent item-value basis for the analysis. Delivery fees and discounts are excluded from the headline revenue metric.

## 5. Attribution methodology

- Attribution window: 7 days after the click.
- Customer and restaurant must match between the click and order.
- The order must occur after the click and within the 7-day window.
- The last eligible click before the order receives attribution.
- Only delivered attributed orders contribute to attributed revenue and ROAS.
- Cancelled and payment-failed attributed orders are reported separately and excluded from attributed revenue.

**Limitation:** Alternative attribution windows were not fully evaluated in the completed analysis. The 7-day window is therefore a documented analytical choice, not proof that it is the uniquely correct window.

## 6. Click and impression definitions

- Raw ad clicks: 804,876.
- Clicks before campaign start: 368.
- Eligible clicks after campaign-date validation: 804,508.
- Served impressions: 35,090,638.
- Headline CTR: eligible clicks divided by served impressions, approximately 2.29%.

**Limitation:** Viewable-impression CTR was not used as the headline metric. It should not be interpreted as equivalent to served-impression CTR.

## 7. Order status definitions

- Delivered: 766,975 cleaned orders.
- Cancelled: 32,060 cleaned orders.
- Payment failed: 12,900 cleaned orders.
- Total cleaned orders: 811,935.

Delivered orders are used for GMV, AOV and attributed revenue. Cancelled and payment-failed orders are excluded from these revenue metrics.

## 8. Week definition

ISO calendar weeks are used for the primary weekly analysis.

Week 20 and Week 21 GMV are compared using the same ISO-week convention. The Week 21 analysis is descriptive and does not, by itself, establish a causal explanation for the movement.

## 9. City standardisation

- Bangalore is normalised to Bengaluru.
- Other city aliases are only normalised when supported by the supplied data and consistency checks.
- No unverified city mappings are assumed.

## 10. Important interpretation distinction

Attributed ROAS measures revenue associated with eligible ad clicks. It does not measure the revenue that would not have occurred without Boost advertising.

Incremental ROAS requires a credible causal estimate of incremental revenue. The DiD analysis is therefore reported separately, including its uncertainty and limitations.

# Tomato Boost — Data Quality Report

## 1. Dataset overview

The project contains seven raw CSV datasets with 1,656,881 total records.

## 2. Data quality findings

| Dataset | Finding | Decision |
|---|---|---|
| Ad clicks | No missing or duplicate rows | Retained |
| Ad impressions | No missing or duplicate rows | Retained |
| Calendar | 1,618 missing festival names on non-festival days | Treated as expected |
| Campaigns | No missing or duplicate rows | Retained |
| Orders | 1,195 exact duplicate rows | Removed exact duplicates |
| Orders | Five conflicting order IDs | Investigated and resolved |
| Orders | 400 missing customer IDs initially | Retained orders; recovered IDs where matching duplicates existed |
| Restaurants | No missing or duplicate rows | Retained |
| Sessions | No missing or duplicate rows | Retained |

## 3. Order cleaning

- Original order rows: 813,135
- Rows after removing exact duplicates: 811,940
- Final cleaned rows: 811,935
- Unique order IDs: 811,935
- Remaining duplicate order IDs: 0
- Remaining missing customer IDs: 397

City labels were standardised by mapping Bangalore to Bengaluru.

The original raw files were preserved. The cleaned order dataset was saved separately at `data/processed/cleaned_orders.csv`.

## 4. Relationship validation

All tested primary keys were unique. All tested foreign-key relationships between campaigns, restaurants, clicks, impressions and orders had zero invalid records.

## 5. Remaining limitations

Customer-level analysis must account for the 397 orders without customer identifiers. Further validation of campaign-to-click restaurant consistency and date relationships is required before final metric calculations.


### Campaign Date Validation

A total of 804,876 advertising click records were checked against their corresponding campaign start and end dates.

- 804,508 clicks occurred within the recorded campaign dates.
- 368 clicks occurred before the campaign start date.
- No clicks occurred after the campaign end date.
- The 368 early clicks affected 229 campaigns.
- Of the early clicks, 277 occurred one day before campaign start, 75 occurred two days before, and 16 occurred three days before.

**Treatment:** The 368 pre-start clicks will be excluded from the primary campaign-performance calculations. They will remain in the raw dataset for auditability. This is an analytical inclusion rule, not proof that the records are erroneous. The underlying cause remains unverified.

### Average Order Value Before and After Boost Launch

The AOV analysis was conducted for restaurants that had at least one Boost campaign, using delivered orders and item value as the revenue measure.

City names were standardised before analysis, and each city was assigned its documented Boost rollout date.

**Key findings:**
- Overall weighted AOV before Boost: ₹584.57.
- Overall weighted AOV after Boost: ₹573.55.
- Overall AOV change: -1.88%.
- Delhi recorded the largest city-level AOV increase (+₹7.78).
- Chennai also recorded an increase (+₹7.47).
- Jaipur recorded the highest AOV in both periods.

**Interpretation:** The pooled AOV decreased after launch, but the change is descriptive and does not establish a causal effect of Boost. Different observation-window lengths, seasonality and changes in restaurant/customer mix may influence the result.
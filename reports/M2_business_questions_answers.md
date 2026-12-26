# M2 – Business Questions and Answers

## Executive summary

The six-month analysis covers 9 cities, 1,080 restaurants and 411 restaurants with at least one Boost campaign.

Total delivered-order GMV was ₹44.02 crore. Boost generated ₹77.74 lakh in raw click spend and ₹2.43 crore in 24-hour attributed delivered revenue, resulting in an attributed ROAS of 3.12x.

These attribution results measure revenue associated with ad clicks, not proven incremental revenue.

## Business questions

| # | Question | Answer | SQL query reference |
|---|---|---|
| 1 | What was total GMV over six months? | ₹44,02,28,493 | [Q1](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 2 | How many restaurants ran Boost at least once? | 411 | [Q2](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 3 | What was overall Boost CTR? | 2.29% | [Q3](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 4 | What share of Boost clicks led to an order? | 5.24% | [Q4](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 5 | What was total ad spend? | ₹77,74,394.02 | [Q5](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 6 | What was sales-measured ROAS? | 3.12x | [Q6](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 7 | Which city had the highest CTR? | Ahmedabad – 3.33% | [Q7](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 8 | Which cuisine converted clicks best? | Pizza – 5.96% | [Q8](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 9 | Is there a meaningful AOV difference between restaurants with and without Boost? | No meaningful difference: ₹573.55 for Boost restaurants versus ₹573.92 for non-Boost restaurants. Difference: ₹0.37 (0.06%), comparing post-launch periods. | [Q9](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 10 | Which week had the lowest GMV in Kolkata? | Week starting 24 August 2026; down ₹3,96,176 (20.9%) from the previous week. | [Q10](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 11 | What share of orders were cancelled or payment failed? | 3.95% cancelled; 1.59% payment failed. | [Q11](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 12 | Which restaurant spent the most? | RCHE093 – Che Street Food Kitchen 93, ₹40,783.67. | [Q12](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 13 | What share of spend came from the top 10% of advertisers? | 19.26% (approximately 19.3%). | [Q13](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 14 | How did Week 21 GMV change against Week 20? | Increased by ₹1,14,736 (0.67%). | [Q14](../notebooks/60_m2_sql_reconciliation.py#L1) |
| 15 | How many distinct customers clicked and then ordered from that restaurant? | 34,483. | [Q15](../notebooks/60_m2_sql_reconciliation.py#L1) |

## Methodology and definitions

- GMV: sum of item value for delivered orders after documented duplicate cleaning.
- CTR: raw clicks divided by served impressions.
- Click conversion: distinct clicks associated with a delivered order within 24 hours, divided by raw clicks.
- Ad spend: total raw click costs, including clicks outside campaign dates.
- Attributed revenue: item value of delivered orders attributed within 24 hours.
- Attributed ROAS: 24-hour attributed delivered revenue divided by raw ad spend.
- Cuisine conversion: distinct converting clicks divided by clicks for that cuisine, using the 24-hour attribution method.
- Order failure shares: cancelled or payment-failed orders divided by all cleaned order attempts.
- Week numbering for Question 14: dataset-relative weeks, with Week 1 beginning 6 April 2026.

## Interpretation and limitations

1. Attributed ROAS is not incremental ROAS. It does not establish what revenue would have occurred without Boost.
2. The 24-hour attribution window is used for the benchmark-aligned M2 answers. The separate 7-day analysis is retained as an attribution sensitivity comparison.
3. The AOV comparison uses Boost and non-Boost restaurant cohorts after their respective city launch dates. The difference is descriptive and does not establish causal impact because restaurant participation was self-selected.
4. The Week 21 GMV movement is a descriptive comparison and should not be presented as proof of a causal effect.
5. Raw ad spend and eligible campaign-date spend are different measures and should not be mixed without explanation.

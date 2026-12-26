# M2 — SQL Query Traceability Index

The 15 answers are in [M2_business_questions_answers.md](M2_business_questions_answers.md). The corresponding executable SQL checks are in [notebooks/60_m2_sql_reconciliation.py](../notebooks/60_m2_sql_reconciliation.py).

| Question | SQL check in reconciliation script |
|---|---|
| Q1 Total GMV | Q1: delivered item value from fact_orders |
| Q2 Boost restaurants | Q2: distinct restaurant_id from raw_campaigns |
| Q3 CTR | Q3: raw click count / served impressions |
| Q4 Click conversion | Q4: distinct 24-hour delivered converting clicks / raw clicks |
| Q5 Ad spend | Q5: sum cost_inr from raw_ad_clicks |
| Q6 Sales-measured ROAS | Q6: 24-hour delivered attributed item value / raw spend |
| Q7 Highest CTR city | Q7: city click and impression aggregates |
| Q8 Highest-converting cuisine | Q8: cuisine-level 24-hour converting clicks / clicks |
| Q9 Boost vs non-Boost AOV | Q9: cohort AOV comparison after city launch dates |
| Q10 Lowest-GMV Kolkata week | Q10: weekly Kolkata GMV and lagged prior-week comparison |
| Q11 Cancellation/payment failure | Q11: status shares over cleaned order attempts |
| Q12 Highest-spending restaurant | Q12: restaurant-level raw click cost aggregation |
| Q13 Top 10% spend share | Q13: advertiser ranking and spend-share calculation |
| Q14 Week 21 vs Week 20 GMV | Q14: dataset-relative week aggregation |
| Q15 Distinct attributed customers | Q15: distinct customer_id from delivered 24-hour attributed orders |

## Reconciliation note
The reconciliation script compares computed values with documented expected values. It should be run against the original project database. The script is an executable audit aid; this index makes the mapping from each business question to its SQL check explicit.
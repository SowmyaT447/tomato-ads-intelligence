# Tomato Ads Intelligence
## Final Project Report

**Project:** Tomato Ads – Boost Advertising Performance and GMV Investigation  
**Analysis period:** 6 April 2026 – 4 October 2026  
**Coverage:** 9 cities  
**Project type:** End-to-end Data Analytics and GenAI-powered Business Intelligence

---

## CFO Memo — Executive Decision

**Subject:** What Boost advertising is delivering — and what should change  
**Project:** Tomato Ads Intelligence | **Period:** 6 April – 4 October 2026

### Executive takeaway

Boost is associated with substantial attributed revenue, but the available evidence does not establish a statistically significant incremental return. The business should optimise and experiment before making a broad pricing or budget expansion.

### What the data tells us

- **Advertising scale:** 804,508 eligible clicks from 35.09 million impressions, with ₹77.71 lakh eligible ad spend and a 2.29% CTR.
- **Attributed performance:** 50,726 delivered orders generated ₹2.92 crore in seven-day attributed revenue, equivalent to **3.76x attributed ROAS**.
- **Incrementality:** The Difference-in-Differences estimate is **0.48x incremental ROAS**, with a 95% confidence interval of **−0.30x to 1.26x** and a GMV p-value of 0.1904. The evidence is inconclusive; attributed ROAS should not be treated as causal return.
- **Kolkata investigation:** Week 21 GMV declined by **20.91%** versus Week 20. Conversion-rate deterioration accounted for approximately **84.4%** of the decline in the Shapley decomposition. Android app version 7.4.0 showed an unusually high UPI failure rate of 64.47%; this is an observational signal requiring engineering validation.

### Recommended business actions

1. **Do not apply a blanket increase in Boost pricing or spend.** Test pricing and bidding changes through controlled experiments, measuring incremental revenue rather than attributed revenue alone.
2. **Improve targeting selectively.** Prioritise campaigns and restaurant segments with stronger conversion and sustainable attributed performance, then validate reallocations with holdout tests before scaling.
3. **Investigate the Kolkata payment issue.** Validate Android 7.4.0 UPI failures using gateway logs and transaction traces before deciding on a rollback or other corrective action.
4. **Introduce an incrementality measurement plan.** Use randomized restaurant or campaign holdouts, monitor conversion and delivered orders, and compare incremental ROAS across segments.
5. **Treat budget optimisation as a scenario, not a guarantee.** The estimated upside is based on historical ROAS assumptions.

### CFO decision requested

Approve controlled pricing and targeting experiments, prioritise the Kolkata payment investigation, and require incremental-lift evidence before committing to a broad Boost expansion.

**Bottom line:** Boost shows promising attributed performance, but the next investment decision should be driven by experimentally validated incremental returns, not attribution alone.

---

## Supporting Analysis and Question Traceability

- [M2 — 15 Business Questions, Answers and SQL references](M2_business_questions_answers.md)
- [M2 — SQL Query Traceability Index](M2_SQL_query_index.md)
- [M3 — Incrementality Analysis](M3_incrementality_analysis.md)
- [M4 — Kolkata Week 21 Root-Cause Investigation](M4_project_week21_kolkata_root_cause.md)
- [M6 — AI Analyst Evaluation and Deployment Status](M6_progress.md)
- [Data Dictionary and Metric Definitions](DATA_DICTIONARY_AND_METRICS.md)

---

## 1. Executive Summary

This project analyses Tomato Ads' Boost advertising performance across nine cities over a six-month period. It combines advertising analytics, order attribution, business performance measurement, incrementality analysis, a focused investigation of a Week 21 GMV decline in Kolkata, and GenAI-powered analytical capabilities.

The analysis found that eligible advertising activity generated **804,508 eligible clicks** from approximately **35.09 million impressions**, with eligible advertising spend of approximately **₹77.71 lakh**. Using a seven-day attribution window, 50,726 delivered orders were attributed to eligible ad clicks, generating approximately **₹2.92 crore in attributed revenue** and a **3.76x attributed ROAS**.

A separate investigation of Kolkata identified a **20.91% GMV decline in project Week 21** compared with project Week 20. Conversion-rate deterioration accounted for the largest share of the decline in the Shapley decomposition. An unusually high UPI payment-failure rate was also observed among Android app version 7.4.0 users. A counterfactual estimate suggests approximately **591 excess failed UPI orders**, representing roughly **₹3.48 lakh** or **88%** of Kolkata's GMV decline. This estimate assumes the affected version would otherwise have had the 1.54% UPI failure rate observed among other Android versions and that affected customers did not complete replacement orders through another route. It is an assumption-based estimate, not proof that the app version caused the GMV decline.

The updated incrementality analysis estimated +₹4,117.62 delivered GMV per treated city-day (p = 0.1904; 95% CI: −₹2,518.99 to +₹10,754.24). Scaled across 224 observed treated post-period city-days, this corresponds to an estimated ₹9.22 lakh incremental GMV and 1,891 incremental delivered orders. Estimated incremental ROAS was 0.48x (95% CI: −0.30x to 1.26x). The effect is not statistically significant, so the analysis does not establish that the advertising rollout caused an increase in GMV.

The project also includes interactive dashboards, a GenAI analyst, a budget allocation scenario tool, a GMV forecasting model, and a daily anomaly detection tool.

## 2. Project Objectives

The project aimed to:

- Measure Boost advertising performance across cities, campaigns, restaurants and cuisines.
- Evaluate click-through rate, click conversion, attributed revenue and ROAS.
- Compare advertising performance across different attribution definitions.
- Investigate the unexplained Kolkata GMV decline in project Week 21.
- Assess whether the staggered advertising rollout was associated with incremental GMV.
- Build interactive dashboards for business users.
- Develop a GenAI-powered analyst for natural-language business questions.
- Explore budget optimization, GMV forecasting and anomaly detection.

## 3. Dataset and Analytical Scope

The analysis covers nine cities over the period from 6 April 2026 to 4 October 2026.

The project dataset includes seven source files:

- Ad clicks
- Ad impressions
- Calendar
- Campaigns
- Orders
- Restaurants
- Sessions

The analysis uses advertising, campaign, restaurant, order and session information to understand performance across the business.

The project uses delivered order item value as the GMV measure unless otherwise specified.

## 4. Advertising Performance Analysis

### 4.1 Overall Advertising Metrics

| Metric | Result |
|---|---:|
| Total raw ad clicks | 804,876 |
| Eligible ad clicks | 804,508 |
| Total impressions | 35,090,638 |
| Eligible advertising spend | ₹77,70,833.48 |
| Click-through rate | 2.29% |
| Seven-day attributed orders matched | 53,760 |
| Seven-day attributed delivered orders | 50,726 |
| Seven-day attributed delivered revenue | ₹2,92,47,342 |
| Seven-day attributed ROAS | 3.76x |
| Seven-day attributed average order value | ₹576.57 |
| Click conversion rate | 6.66% |

### 4.2 Seven-Day Attribution

The seven-day attribution analysis matches eligible advertising clicks to orders within a seven-day attribution window.

The resulting order status breakdown was:

| Order status | Attributed orders |
|---|---:|
| Delivered | 50,726 |
| Cancelled | 2,120 |
| Payment failed | 914 |
| **Total matched orders** | **53,760** |

Only delivered attributed revenue is included in the seven-day ROAS calculation.

**Formula:**

Seven-day attributed ROAS = Seven-day delivered attributed revenue / Eligible advertising spend

The resulting attributed ROAS was **3.76x**.

This is an attribution-based performance metric. It should not be interpreted as incremental or causal return on advertising spend.

### 4.3 Twenty-Four-Hour Attribution

A separate analysis used a 24-hour attribution window and raw advertising spend.

- 24-hour attributed ROAS: **3.12x**
- Seven-day attributed ROAS: **3.76x**

These values use different attribution windows and spend definitions. They should not be compared as if they were calculated using identical methodology.

### 4.4 Additional Business Findings

- The dataset contains 1,080 restaurants.
- 411 restaurants have Boost campaigns.
- Ahmedabad recorded the highest overall CTR at approximately 3.33%.
- Pizza cuisine recorded the highest 24-hour click conversion rate at approximately 5.96%.
- The top 10% of advertisers accounted for approximately 19.26% of advertising spend.
- Boost and non-Boost restaurant AOVs were very similar in the descriptive comparison: ₹573.55 and ₹573.92 respectively.

The AOV comparison is descriptive and does not establish that Boost advertising has no effect on order value.

## 5. Incrementality Analysis

### 5.1 Objective

The incrementality analysis examined whether cities receiving the earlier Boost advertising rollout experienced a change in GMV relative to cities in the comparison group.

### 5.2 Methodology

A Difference-in-Differences (DiD) approach was used.

- Treatment cities: Bengaluru, Hyderabad, Pune and Chennai.
- Comparison cities: Ahmedabad, Delhi, Jaipur, Kolkata and Mumbai.
- Treatment date: 1 June 2026.
- Pre-treatment period: 6 April – 31 May 2026.
- Post-treatment period: 1 June – 26 July 2026.

### 5.3 Results

| Measure | Result |
|---|---:|
**Updated reproducible model results** (from `analysis/incremental.py`):

| Measure | Result |
|---|---:|
| Delivered GMV DiD effect per treated city-day | +₹4,117.62 |
| GMV p-value | 0.1904 |
| GMV 95% confidence interval per city-day | −₹2,518.99 to +₹10,754.24 |
| Observed treated post-period city-days | 224 |
| Scaled estimated incremental GMV | ₹9,22,347.80 |
| Scaled GMV 95% confidence interval | −₹5,64,254.44 to +₹24,08,950.04 |
| Delivered-orders effect per treated city-day | +8.44 |
| Delivered-orders p-value | 0.0709 |
| Scaled estimated incremental delivered orders | 1,891.40 |
| Early-city post-period ad spend | ₹19,04,663.64 |
| Incremental ROAS | **0.48x** |
| Incremental ROAS 95% confidence interval | −0.30x to +1.26x |

The model uses city and date fixed effects with standard errors clustered by city and a small-sample t-based inference option. The earlier pre-trend diagnostics remain separate: the initial interaction p-value was 0.7730; the HAC gap-trend p-value was 0.2876 (estimated daily gap trend ₹62.10; 95% CI −₹52.35 to +₹176.55).

A placebo test using a false treatment date of 1 May 2026 estimated +₹2,402.50 daily GMV, with a p-value of 0.4158.

### 5.4 Interpretation and Limitations

The updated estimated DiD effect is positive, but it is not statistically significant at conventional significance levels. The confidence interval includes zero. The 0.48x incremental ROAS is an uncertain point estimate, not a confirmed return. The scaled totals multiply the city-day coefficient and its confidence interval by the 224 observed treated post-period city-day rows.

The analysis also has important limitations:

- Only nine city-level clusters are available, making cluster-robust inference fragile.
- The rollout was not randomised.
- City-specific changes may influence GMV.
- Missing city-days are not automatically inserted as zero-valued observations in the current implementation.
- Only one placebo date was tested.

**Conclusion:** The analysis does not establish a statistically significant causal GMV lift from the early advertising rollout. Further controlled experimentation would be required to measure incremental impact reliably.

## 6. Kolkata Week 21 GMV Investigation

### 6.1 Problem Identification

The investigation focused on the GMV decline in Kolkata during project Week 21.

| Metric | Project Week 20 | Project Week 21 |
|---|---:|---:|
| GMV | ₹18,95,020 | ₹14,98,844 |
| Sessions | 19,664 | 19,382 |
| Delivered orders | 3,344 | 2,704 |
| Conversion rate | 17.01% | 13.95% |
| AOV | ₹566.69 | ₹554.31 |

Kolkata GMV declined by **₹3,96,176 (-20.91%)**.

### 6.2 Shapley Decomposition

The GMV decline was decomposed into changes in sessions, conversion rate and average order value.

| Driver | GMV impact | Share of decline |
|---|---:|---:|
| Sessions | -₹24,474 | 6.2% |
| Conversion rate | -₹3,34,263 | 84.4% |
| AOV | -₹37,439 | 9.4% |
| **Total** | **-₹3,96,176** | **100%** |

The conversion-rate decline was the largest contributor to the GMV reduction.

### 6.3 App-Version and Payment Investigation

A further investigation compared delivered-order conversion and UPI payment failures across app versions.

Android delivered-order conversion:

| App version | Delivered-order conversion |
|---|---:|
| 7.3.5 | 17.34% |
| 7.4.0 | 9.31% |
| 7.4.1 | 17.13% |

Deduplicated UPI payment-failure results:

| Android app version | Unique UPI orders | Failed UPI orders | Failure rate |
|---|---:|---:|---:|
| 7.3.5 | 323 | 4 | 1.24% |
| 7.4.0 | 940 | 606 | 64.47% |
| 7.4.1 | 260 | 5 | 1.92% |

The results show a strong association between app version 7.4.0 and elevated UPI payment failures in the observed data.

The 9.31% delivered-order conversion rate and 64.47% UPI payment-failure rate are different measures and should not be treated as interchangeable.

### 6.4 Counterfactual Estimate of Potential GMV Impact

A counterfactual calculation estimates that approximately **591 excess failed UPI orders** occurred among Android 7.4.0 users. Their estimated value is approximately **₹3.48 lakh**, equivalent to roughly **88%** of Kolkata's ₹3,96,176 Week 21 GMV decline.

This estimate assumes that, absent the suspected version-specific issue, Android 7.4.0 UPI orders would have experienced the **1.54% failure rate observed among other Android versions**. It also assumes that affected customers did not successfully reorder using another payment method or channel. The calculation is therefore a scenario-based estimate of potential exposure, not a measured causal contribution to the GMV decline. It should not be added to the Shapley decomposition as an independently measured component.

### 6.5 Recommendations

1. Investigate payment gateway response codes for Android version 7.4.0.
2. Compare gateway logs and transaction traces across app versions.
3. Verify the app rollout timeline and affected user population.
4. Reproduce the UPI payment flow in a controlled environment.
5. Consider rollback only after engineering validation.
6. Monitor payment success, conversion and delivered orders by app version.

**Important limitation:** The analysis identifies an observational pattern. It does not prove that version 7.4.0 caused the payment failures.

### 6.6 Overall Project Week 21 Context

The overall project-wide GMV comparison is different from the Kolkata-specific investigation.

| Scope | Week 20 GMV | Week 21 GMV | Change |
|---|---:|---:|---:|
| Overall project | ₹1,72,49,386 | ₹1,73,64,122 | +₹1,14,736 (+0.67%) |
| Kolkata | ₹18,95,020 | ₹14,98,844 | -₹3,96,176 (-20.91%) |

The overall project recorded a small GMV increase, while Kolkata experienced a significant decline. Both findings are valid because they represent different geographical scopes.

Project weeks are dataset-relative weeks beginning Monday, 6 April 2026. They should not be confused with ISO calendar week numbering.

## 7. GenAI-Powered Analyst

### 7.1 Architecture

The GenAI analyst allows users to ask business questions in natural language and receive analytical responses supported by SQL queries.

Key components include:

- FastAPI backend.
- Groq-hosted `openai/gpt-oss-120b` model as the primary provider.
- Gemini fallback provider using the OpenAI-compatible API; live failover remains pending verification.
- DuckDB analytical database.
- SQL generation and validation.
- Approved table and column controls.
- Read-only query execution.
- Headline result extraction and validation.

The analyst endpoint is:

`POST /api/ask`

The FastAPI analyst is publicly deployed at https://tomato-ads-ai-analyst.onrender.com, with interactive API documentation at https://tomato-ads-ai-analyst.onrender.com/docs. The deployment URL is documented in the project README and M6 progress report. The latest deployment and Gemini failover behaviour should be confirmed with a live smoke test before describing the fallback as verified.

### 7.2 Evaluation Results

The numerical evaluation used 20 defined business questions and compared the generated SQL results against independent reference SQL.

| Evaluation metric | Result |
|---|---:|
| Tests defined | 20 |
| Tests recorded | 20 |
| SQL accuracy tests passed | 20 |
| Failed SQL accuracy tests | 0 |
| Headline values matched | 20 |
| Missing headline values | 0 |
| Headline mismatches | 0 |
| Rate limits | 0 |
| Errors | 0 |
| Cache hits | 20 |
| New API calls | 0 |

**Recorded SQL accuracy: 100%.**

The evaluation reused cached AI responses. It validates the recorded SQL and headline values against independent reference results; it does not represent 20 fresh live API executions.

Privacy refusal tests are not included in the numerical accuracy score.

## 8. Bonus Analytical Tools

### 8.1 Budget Optimizer

The budget optimizer evaluates campaign performance and generates a scenario-based allocation recommendation using historical ROAS.

| Measure | Result |
|---|---:|
| Eligible campaigns | 411 |
| Current spend | ₹77,70,833.48 |
| Current attributed revenue | ₹2,92,47,342 |
| Recommended attributed revenue | ₹3,19,26,460.38 |
| Estimated revenue change | ₹26,79,118.38 |

The estimated increase is a scenario based on historical ROAS assumptions and allocation rules. It is not a causal or guaranteed revenue forecast.

### 8.2 GMV Forecast

The forecasting tool uses city-level weekday historical averages to estimate future GMV.

Evaluation setup:

- Training period: 6 April – 6 September 2026.
- Holdout period: 7 September – 4 October 2026.
- Holdout duration: 28 days.
- Forecast horizon: 14 days.
- Forecast coverage: 9 cities.

| Metric | Result |
|---|---:|
| WAPE | 5.68% |
| MAE | ₹15,514.95 per city-day |

The model uses empirical residual-based 80% prediction intervals.

Limitations include the absence of explicit trend and growth modelling, and the possibility that promotions, weather, market changes and other external factors may affect actual GMV.

### 8.3 Daily Anomaly Detection

The anomaly detection tool monitors unusual movements in daily city-level metrics.

Methodology:

- Trailing 28-day median and median absolute deviation (MAD).
- Minimum 14 baseline observations.
- Robust z-score threshold of 3.
- Minimum movement threshold of 15% for relevant drops or spend increases.

Results:

| Measure | Result |
|---|---:|
| Cities monitored | 9 |
| Daily city records | 1,638 |
| Total alerts | 31 |
| Advertising spend spikes | 26 |
| Conversion drops | 5 |

The alerts identify unusual movements requiring investigation. They do not independently establish the causes of those movements.

## 9. Dashboards and Deliverables

The project includes:

### Main Advertising Dashboard

Provides an overview of:

- Advertising spend.
- Impressions and clicks.
- CTR.
- Seven-day attributed orders.
- Attributed revenue.
- ROAS.
- Daily spend trends.
- City and cuisine performance.
- Top campaign performance.

### Restaurant Performance Dashboard

Provides restaurant-level performance analysis, including:

- Spend, impressions and clicks.
- CTR.
- Delivered attributed orders.
- Attributed revenue and ROAS.
- Daily performance trends.
- Campaign-level performance.

### GenAI Analyst

Supports natural-language business questions through a validated, read-only SQL workflow.

### Additional Deliverables

- Data quality and metric definition reports.
- Business question analysis.
- Incrementality analysis.
- Kolkata Week 21 root-cause investigation.
- GenAI evaluation results.
- Budget optimizer outputs.
- GMV forecast and backtest results.
- Daily anomaly reports.

## 10. Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data analysis | Pandas, NumPy |
| Database | DuckDB |
| SQL | Analytical SQL, CTEs, aggregations and joins |
| Dashboards | Streamlit |
| API | FastAPI |
| GenAI | Groq API, `openai/gpt-oss-120b` |
| Data visualization | Plotly |
| Version control | Git and GitHub |

## 11. Data Governance and Reproducibility

The public repository includes a reduced demo database for dashboard and project demonstration.

The original raw CSV files and deployment database are not included in the public repository. The database generation workflow requires the original local deployment database, so the public repository alone does not reproduce the entire database-generation process from raw source files.

The public demo database uses surrogate identifiers and excludes customer/contact fields. However, surrogate identifiers and retained business-level details do not guarantee complete anonymisation.

Credentials and local secrets are excluded from version control.

## 12. Overall Limitations

The findings should be interpreted with the following limitations:

1. Advertising attribution does not establish incremental impact.
2. The DiD analysis is observational and statistically inconclusive.
3. The Kolkata app-version findings require engineering and payment-gateway validation.
4. The budget optimizer is a historical-ROAS scenario, not a guaranteed revenue outcome.
5. GMV forecast performance may change under external market conditions.
6. Anomaly alerts identify unusual patterns, not root causes.
7. GenAI evaluation results are based on cached responses rather than fresh live API executions.
8. Public demo data does not include the original raw source files or deployment database.

## 13. Recommendations and Next Steps

Based on the analysis, the following actions are recommended:

- Investigate the UPI payment-failure pattern observed for Android version 7.4.0.
- Improve conversion monitoring by city, app version, payment method and platform.
- Use controlled experiments to measure incremental advertising impact.
- Treat budget optimizer outputs as scenarios and validate proposed reallocations through experiments.
- Monitor forecast errors and anomaly alerts regularly.
- Expand GenAI evaluation with fresh live API tests and additional safety and privacy tests.
- Maintain consistent metric definitions across dashboards, reports and analytical tools.

## 14. Conclusion

Tomato Ads Intelligence delivers an end-to-end analytical view of advertising performance and business outcomes across nine cities.

The project measures advertising performance using clearly defined attribution metrics, investigates a significant city-level GMV decline, assesses the limitations of causal measurement, and provides business-facing dashboards and GenAI-assisted analysis.

The most important findings are:

- Seven-day attributed ROAS of 3.76x.
- A 20.91% GMV decline in Kolkata during project Week 21, driven primarily by conversion-rate deterioration.
- A notable UPI payment-failure pattern associated with Android app version 7.4.0; a counterfactual estimate suggests approximately 591 excess failed UPI orders worth ₹3.48 lakh, subject to explicit assumptions and engineering validation.
- An observational DiD estimate of 0.48x incremental ROAS, with confidence intervals spanning zero and no statistically significant causal GMV lift established.
- Successful 20/20 cached GenAI SQL evaluation.
- Additional budget optimization, GMV forecasting and anomaly detection capabilities.

The project demonstrates how data engineering, analytical SQL, business metrics, statistical methods, interactive dashboards and GenAI can be combined to support evidence-based business decisions.

---

**End of Report**
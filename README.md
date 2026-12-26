# Tomato Ads Intelligence

**End-to-end advertising analytics, incrementality investigation and GenAI-powered business intelligence.**

An analytics and decision-support platform investigating Tomato Boost advertising performance across nine Indian cities. The project combines data engineering, campaign measurement, business analytics, interactive dashboards, forecasting, anomaly detection and a read-only AI analyst.

## Project overview

The project analyzes six months of advertising, orders, restaurant and session data from 6 April to 4 October 2026.

### Overall project Week 21

Overall GMV increased from ₹17,249,386 in Week 20 to ₹17,364,122 in Week 21, a rise of approximately 0.67%. This contrasts with Kolkata, where GMV declined by 20.91%.

### Key business findings

- **804,508** eligible ad clicks across **35.09 million** impressions.
- **₹77.71 lakh** in eligible advertising spend.
- **53,760** orders attributed within a seven-day last-click attribution window.
- **₹2.92 crore** in delivered attributed revenue.
- **3.76x** attributed return on ad spend (ROAS).
- **Kolkata Week 21 GMV decline:** ₹3,96,176, representing a **20.91%** decrease compared with Week 20.
- **Primary GMV decline driver:** Conversion rate, accounting for approximately 84.4% of the decline in the Shapley decomposition.
- **Payment investigation:** Kolkata Android app version 7.4.0 recorded a 64.47% UPI payment-failure rate in Week 21, compared with 1.24% for version 7.3.5 and 1.92% for version 7.4.1.

**Important interpretation:** The Android 7.4.0 UPI pattern is a strong observational association and investigation lead, not proof of a confirmed software defect or causal mechanism.

**Measurement caveat:** Attributed ROAS is not incremental ROAS. The observational incrementality analysis did not establish a statistically significant causal advertising lift.

## Live dashboards

- [Ads Team Performance Dashboard](https://tomato-ads-intelligence-ysekdtmpnfp64wlulxmwms.streamlit.app/)
- [Restaurant Performance Dashboard](https://tomato-ads-intelligence-ysekdtmpnfp64wlulxmwms.streamlit.app/Restaurant_Performance)

## Project components

### 1. Data engineering and quality

- Data profiling, cleaning and validation.
- DuckDB analytical database.
- Dimensional models and SQL quality checks.
- Python and SQL metric reconciliation.

### 2. Business analytics

- Advertising spend, impressions, clicks and CTR.
- City, cuisine and restaurant performance.
- Seven-day order attribution and ROAS.
- Campaign performance measurement.
- Week 21 city-level GMV investigation.
- Conversion, platform and app-version analysis.
- Difference-in-differences incrementality investigation.

### 3. Interactive dashboards

- Ads Team Performance Dashboard.
- Restaurant Performance Dashboard.
- Interactive business performance exploration and decision support.

### 4. GenAI Analyst

A read-only FastAPI analyst that accepts natural-language business questions and generates SQL against approved analytical tables.

- API endpoint: `POST /api/ask`
- Primary LLM: Groq `openai/gpt-oss-120b`; automatic fallback: Gemini `gemini-3.8-flash` via the OpenAI-compatible API.
   - Provider keys are configured as Render secrets (`GROQ_API_KEY` and `GEMINI_API_KEY`); never commit API keys.
- Analytical database: DuckDB
- SQL validation and table allowlisting.
- Read-only database access.

**Evaluation status (26 Dec 2026):** The stored cached evaluation contains 20/20 headline-value matches, but it reused cached responses and made zero fresh API calls. A later uncached live run completed 7 numerical checks, all correct, before Groq's daily request quota was exhausted (HTTP 429, 100/100 requests). The remaining 13 questions were blocked and are not scored as incorrect. A complete 20-question live accuracy result is therefore **not yet verified**. See [M6 evaluation notes](reports/M6_progress.md) and the [live evaluation runner](scripts/evaluate_live_api.py).

- Live API: https://tomato-ads-ai-analyst.onrender.com
- Swagger/OpenAPI: https://tomato-ads-ai-analyst.onrender.com/docs

### 5. Bonus decision-support tools

- Campaign budget optimizer.
- City-level GMV forecasting.
- Daily anomaly alerts.

These outputs are analytical scenarios and investigation signals, not guaranteed business outcomes or causal estimates.

### Bonus tool results

- **Budget optimizer:** Estimated ₹26.79 lakh additional attributed revenue under historical ROAS assumptions. This is a scenario, not a causal forecast.
- **GMV forecasting:** 28-day holdout WAPE of 5.68% across city-day predictions.
- **Anomaly detection:** 31 alerts across nine cities, comprising 26 ad-spend spikes and five conversion drops.


## Repository structure

- `api/` — GenAI analyst API and SQL engine.
- `bonus/` — Budget optimizer, forecast and anomaly detection.
- `config/` — Semantic-layer configuration.
- `dashboards/` — Streamlit dashboards.
- `database/` — Public demonstration database and database-generation script.
- `notebooks/` — Analysis and validation scripts.
- `reports/` — Business findings, root-cause investigation and evaluation summaries.
- `sql/` — Analytical models and data-quality tests.

## Run locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the main dashboard:

```bash
streamlit run dashboards/app.py
```

Run the API:

```bash
uvicorn api.app:app --reload
```

Example API request:

```json
{
  "question": "Which cuisine has the highest ad click conversion rate?"
}
```

## Data and privacy

The repository includes a reduced demonstration database with generated surrogate click and order identifiers.

Raw source CSVs, customer-level source data, local development databases and API credentials are not included.

The demonstration database still contains detailed advertising event records and business-level information; it should not be treated as fully anonymized.

## Analytical limitations

- Boost adoption was not randomized; restaurants self-selected into campaigns.
- The difference-in-differences estimate is observational and statistically inconclusive.
- Attributed ROAS does not establish causal advertising lift.
- The Kolkata app-version and payment-method findings are observational associations requiring technical validation.
- Forecasts and anomaly alerts rely on historical patterns and require business validation.

## Data dictionary and SQL traceability

- [Data dictionary and metric definitions](docs/data_dictionary.md)
- [M2 SQL query traceability index](reports/M2_SQL_query_index.md)
- [Additional not-null and relationship checks](sql/05_required_not_null_tests.sql)

## Project reports

- [Kolkata Week 21 Root-Cause Investigation](reports/M4_project_week21_kolkata_root_cause.md)
- [ISO Calendar Week Root-Cause Analysis](reports/M4_week21_root_cause_analysis.md)
- [Business Questions and Answers](reports/M2_business_questions_answers.md)
- [Incrementality Analysis](reports/M3_incrementality_analysis.md)
- [GenAI Evaluation Results](reports/M6_progress.md)
- [Final Project Report](reports/FINAL_PROJECT_REPORT.md)
- [Data Dictionary and Metric Definitions](reports/DATA_DICTIONARY_AND_METRICS.md)
- [AI Analyst Deployment Guide](reports/AI_ANALYST_DEPLOYMENT_GUIDE.md)
- [M2 SQL Reconciliation](notebooks/60_m2_sql_reconciliation.py)

## Technology stack

Python, Pandas, NumPy, DuckDB, SQL, Streamlit, Plotly, FastAPI, SQLGlot, Groq and the OpenAI-compatible Gemini client.
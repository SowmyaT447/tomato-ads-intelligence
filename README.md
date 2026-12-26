# Tomato Ads Intelligence

**Ads performance analytics, incrementality investigation and GenAI-powered business intelligence.**

An end-to-end analytics project investigating Tomato Boost advertising across nine Indian cities, with campaign measurement, restaurant dashboards, a read-only AI analyst and decision-support tools.

## Project overview

The project analyzes six months of advertising, orders, restaurant and session data from 6 April to 4 October 2026.

### Key findings

- 804,508 eligible ad clicks and 35.09 million impressions.
- INR 77.71 lakh eligible advertising spend.
- 53,760 orders attributed within a seven-day last-click window.
- INR 2.92 crore delivered attributed revenue.
- 3.76x attributed ROAS.
- Week 21 GMV declined by 0.71% compared with week 20. The descriptive decomposition identifies average order value as the largest contributor.

**Measurement caveat:** Attributed ROAS is not incremental ROAS. The observational incrementality analysis did not establish a statistically significant causal lift.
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
- Advertising spend and click performance.
- City and cuisine analysis.
- Campaign and restaurant performance.
- Seven-day order attribution.
- Week 21 GMV investigation.
- Difference-in-differences incrementality analysis.

### 3. Interactive dashboards
- Ads Team Performance Dashboard.
- Restaurant Performance Dashboard.

Live dashboard: [Add Streamlit URL]

### 4. GenAI Analyst
A read-only FastAPI analyst that accepts natural-language business questions and generates SQL against approved analytical tables.

Endpoint: `POST /api/ask`

Security controls include SQL validation, table allowlisting and read-only database access.

Evaluation: 20 planned test cases. Evaluation results and API quota limitations are documented separately.

### 5. Bonus decision-support tools
- Campaign budget optimizer.
- City-level GMV forecasting.
- Daily anomaly alerts.

These outputs are analytical scenarios and investigation signals, not guaranteed business outcomes.

## Repository structure

- `api/` — GenAI analyst API and SQL engine.
- `bonus/` — Budget optimizer, forecast and anomaly detection.
- `config/` — Semantic-layer configuration.
- `dashboards/` — Streamlit dashboards.
- `database/` — Public demonstration database and database-generation script.
- `notebooks/` — Analysis and validation scripts.
- `reports/` — Business findings and evaluation summaries.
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

API request example:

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
- Forecasts and anomaly alerts rely on historical patterns and require business validation.

## Project report

[Add public report link]

## Technology stack

Python, Pandas, NumPy, DuckDB, SQL, Streamlit, Plotly, FastAPI, SQLGlot and Groq.

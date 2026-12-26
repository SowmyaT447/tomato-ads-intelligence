# M6 — GenAI Analyst Progress

## Implemented capabilities

1. Configured Groq API integration using `openai/gpt-oss-120b`.
2. Created the semantic layer configuration in `config/semantic_layer.yaml`.
3. Implemented a read-only DuckDB SQL execution engine.
4. Developed the AI analyst in `api/analyst.py`.
5. Implemented the FastAPI POST endpoint `/api/ask`.
6. Implemented SQL validation, table allowlisting and read-only query controls.
7. Completed 23 targeted SQL safety and execution tests (23/23 passed).
8. Implemented a 20-question evaluation framework with reference values and generated-SQL capture.
9. Validated key business metrics against the analytical database.
10. Added chart payload support to the API response.

## Evaluation results and interpretation

### Cached evaluation
The stored evaluation artifact records 20/20 headline-value matches (100%) with 20 cache hits and zero new API calls in that final cached run. This is a replay of previously recorded responses and is **not a measurement of 20 fresh live model executions**.

### Fresh live API evaluation
A subsequent uncached run attempted 20 questions against the deployed API on 26 December 2026.

- 7 numerical questions returned correct values before the provider quota was exhausted.
- The remaining 13 questions could not be evaluated because Groq returned HTTP 429 after the daily requests-per-day quota reached 100/100.
- The blocked questions returned no usable SQL/value and are classified as **not evaluated**, not as incorrect answers.
- Observed result: 7/7 completed numerical checks passed; the full 20-question live accuracy remains unverified.
- No 20/20 live accuracy claim is made.

The quota failure is an external model-provider limit, not evidence that the 13 unanswered questions were answered incorrectly. A fresh full run requires quota availability or a provider plan with sufficient request capacity.

### Manual smoke tests
- Total raw ad spend returned ₹77,74,394.02 using `raw_ad_clicks`.
- The ambiguous question “Who is the best restaurant?” correctly requested a metric/clarification rather than selecting an arbitrary winner.

## Key validated capabilities

- Advertising performance metrics and spend definitions.
- Seven-day attributed revenue and ROAS.
- Restaurant and campaign metrics.
- Delivered GMV and order-status metrics.
- Raw ad clicks and user sessions.
- SQL generation and execution against approved tables.
- Read-only SQL safety validation and ambiguity handling.
- Chart and SQL fields in API responses.

## Limitations

- The evaluation covers 20 defined questions and does not establish accuracy for every possible natural-language query.
- The full 20-question fresh live evaluation is incomplete due to the Groq daily request quota.
- City-level answers should be checked for complete nine-city coverage before claiming that capability as verified.
- Attributed ROAS is not incremental ROAS.
- SQL safety tests are targeted validations, not a complete security certification.

### Provider resilience update (26 December 2026)

- Added a Groq-primary / Gemini-fallback provider path in `api/analyst.py`.
- Added the OpenAI-compatible client dependency and configured Gemini through the Render `GEMINI_API_KEY` secret.
- The new fallback code is committed to GitHub. It still requires a successful latest Render deployment and one controlled live fallback test; do not describe failover as live-verified until that test passes.
- No API keys are stored in the repository.

## Deployment status

- Streamlit ads-team dashboard: publicly deployed.
- Streamlit restaurant-facing dashboard: publicly deployed.
- FastAPI GenAI analyst: publicly deployed at https://tomato-ads-ai-analyst.onrender.com
- Swagger/OpenAPI documentation: https://tomato-ads-ai-analyst.onrender.com/docs

## Evaluation artifacts

- Cached evaluation results: `reports/M6_evaluation_results.csv`
- Fresh live evaluation runner: `scripts/evaluate_live_api.py`
- Nine-city categorical coverage smoke test: `scripts/test_city_coverage.py` (run after provider quota reset; not yet executed successfully)
- Fresh live evaluation output is generated locally at `reports/M6_live_api_evaluation.csv`; it is not represented as a complete 20-question pass.
- Semantic layer: `config/semantic_layer.yaml`

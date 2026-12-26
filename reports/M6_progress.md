# M6 — GenAI Analyst Progress

## Completed

1. Configured Groq API integration using `openai/gpt-oss-120b`.
2. Created the semantic layer configuration.
3. Implemented a read-only DuckDB SQL execution engine.
4. Developed the AI analyst in `api/analyst.py`.
5. Implemented the FastAPI POST endpoint `/api/ask`.
6. Tested the API through Swagger UI.
7. Implemented SQL validation and query safety controls.
8. Completed 23 targeted SQL safety and execution tests (23/23 passed).
9. Validated key business metrics against the analytical database.
10. Implemented a 20-question GenAI evaluation framework.
11. Fixed evaluation result extraction to identify the first numeric value in SQL result rows, including queries that return both a dimension and a metric.

## Evaluation results

- Total evaluation questions: 20
- Successful evaluations: 20
- Failed evaluations: 0
- SQL accuracy: 100.00%
- Headline value matches: 20/20
- Missing headline values: 0
- Headline value mismatches: 0
- Rate-limited requests: 0
- Evaluation errors: 0
- Cache hits: 20
- New API calls during the final evaluation: 0

The final evaluation passed all 20 test cases. SQL results were compared against independent reference SQL, and headline values were validated separately.

## Key validated capabilities

- Advertising performance metrics.
- Seven-day attributed revenue and ROAS.
- Twenty-four-hour attributed ROAS.
- Restaurant and campaign metrics.
- Delivered GMV and order status metrics.
- Raw ad clicks and user sessions.
- Cuisine-level click conversion analysis.
- Read-only SQL execution and safety validation.

## Limitations

- The evaluation covers 20 defined analytical questions and does not establish accuracy for every possible natural-language query.
- Final evaluation responses were served from the evaluation cache; the final run made no new API calls.
- Attributed ROAS is not incremental ROAS.
- SQL safety tests are targeted validations, not a complete security certification.
- Public API deployment is pending.

## Deployment status

- Streamlit dashboards: Publicly deployed and accessible.
- FastAPI GenAI analyst: Locally implemented and tested.
- Public API deployment: Pending.

## Evaluation artifacts

- Evaluation results: `reports/M6_evaluation_results.csv`
- AI response cache: `reports/M6_ai_response_cache.json`
- Evaluation script: `notebooks/53_evaluate_analyst.py`
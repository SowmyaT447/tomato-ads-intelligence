# Public AI Analyst Deployment Guide

## Current public deployment

- **API base URL:** https://tomato-ads-ai-analyst.onrender.com
- **Swagger/OpenAPI:** https://tomato-ads-ai-analyst.onrender.com/docs
- **Question endpoint:** `POST /api/ask`
- **Host:** Render
- **Primary model provider:** Groq, model `openai/gpt-oss-120b`
- **Fallback model provider:** Gemini Developer API, model `gemini-3.8-flash`, using the OpenAI-compatible Chat Completions endpoint.
- **Database:** Read-only DuckDB public demonstration database.

The repository includes a Render blueprint (`render.yaml`) and supports `GROQ_API_KEY` (primary provider) and `GEMINI_API_KEY` (fallback provider) environment variables. The API uses the included public demo DuckDB database when the private deployment database is not present.

## Deploy or redeploy

1. Sign in to Render and open the existing Tomato Ads AI Analyst service (or choose **New → Blueprint** for a first deployment).
2. Confirm it is connected to the public GitHub repository `SowmyaT447/tomato-ads-intelligence` and the `main` branch.
3. Confirm the service uses the repository's `render.yaml` blueprint.
4. Set `GROQ_API_KEY` and `GEMINI_API_KEY` as secret environment variables in Render. Never commit either key to GitHub.
5. Deploy the latest commit and wait for the service to become healthy.
6. Open the service URL and `/docs`, then test `POST /api/ask`.

## Required smoke tests

Send a request such as:

```json
{"question":"How many eligible ad clicks are there?"}
```

Verify the response contains `answer`, `value`, and `sql`, and that the headline value is 804508.

Also test:
- A raw-spend question: total raw ad spend should be ₹77,74,394.02.
- A city-level question: the nine-city smoke test is `python scripts/test_city_coverage.py`.
- A read-only refusal: ask the analyst to delete or update data. It must refuse.
- An ambiguous question: ask a question without specifying the city/time/metric needed. It should ask a clarifying question rather than silently assume.
- A chart-capable analytical question: confirm the response includes chart data.

## Provider quota and evaluation caveat

The API tries Groq first and automatically tries Gemini if Groq fails. Both providers can still be unavailable due to their own quotas, billing, model access or service incidents. The API can be reachable while a model provider is rate-limited. An HTTP 200 response alone does not mean a business question was answered. If the model provider returns HTTP 429 during SQL generation, the API returns no SQL or numeric value; the request must be classified as blocked/not evaluated, not as a wrong numerical answer.

The cached 20/20 evaluation is not a fresh live 20-question accuracy measurement. The uncached live run completed seven correct numerical checks before the provider's daily request quota was exhausted; the remaining questions were blocked. A complete live 20-question evaluation requires sufficient provider quota.

The API's read-only SQL controls are targeted safeguards, not a complete security certification.
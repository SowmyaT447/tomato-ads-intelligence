# Public AI Analyst Deployment Guide

The repository now includes a Render blueprint (`render.yaml`) and supports the `GROQ_API_KEY` environment variable. The API uses the included public demo DuckDB database when the private deployment database is not present.

## Deploy
1. Sign in to Render and choose **New → Blueprint**.
2. Connect the public GitHub repository `SowmyaT447/tomato-ads-intelligence`.
3. Select the repository's `render.yaml` blueprint.
4. Add `GROQ_API_KEY` as a secret environment variable in Render. Never commit the key to GitHub.
5. Deploy and wait for the service to become healthy.
6. Open the service URL plus `/docs` and test `POST /api/ask`.

## Required smoke tests
Send a request such as:
```json
{"question":"What is the total number of eligible ad clicks?"}
```
Verify the response contains `answer`, `value`, and `sql`, and that the headline value is 804508.

Also test:
- A read-only refusal: ask the analyst to delete or update data. It must refuse.
- An ambiguous question: ask a question without specifying the city/time/metric needed. It should ask a clarifying question rather than silently assume.
- A chart-capable analytical question: confirm the user-facing analyst experience renders a chart as required by the brief.

## Important
A Render blueprint is deployment configuration, not proof of a live deployment. The API is only complete for submission after the service has deployed successfully and the public endpoint has been tested. The Groq key must be supplied by the repository owner in Render.

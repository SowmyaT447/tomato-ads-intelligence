
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Any

from api.analyst import ask_analyst

app = FastAPI(
    title="Tomato Ads AI Analyst",
    description="Read-only GenAI analytics API",
    version="1.0.0"
)


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=1000
    )


class AskResponse(BaseModel):
    answer: str = Field(
        ...,
        description="Natural-language answer or safe fallback summary."
    )
    value: str | None = Field(
        default=None,
        description="Headline value for single-row KPI results."
    )
    sql: str | None = Field(
        default=None,
        description="Read-only SQL query executed against the demo database."
    )
    chart: dict[str, Any] | None = Field(
        default=None,
        description=(
            "Optional chart payload. Includes chart_type, x_key, "
            "series, and data for supported multi-row query results."
        ),
        json_schema_extra={
            "examples": [
                {
                    "chart_type": "bar",
                    "x_key": "city",
                    "series": [
                        {"data_key": "eligible_clicks", "label": "eligible_clicks"}
                    ],
                    "data": [
                        {"city": "Chennai", "eligible_clicks": 118847},
                        {"city": "Bengaluru", "eligible_clicks": 112837}
                    ]
                }
            ]
        }
    )


@app.get("/")
def home():
    return {
        "message": "Tomato Ads AI Analyst API is running."
    }


@app.post("/api/ask", response_model=AskResponse)
def ask_question(request: AskRequest):

    try:
        result = ask_analyst(request.question)

        return AskResponse(
            answer=result["answer"],
            value=result.get("value"),
            sql=result.get("sql"),
            chart=result.get("chart")
        )

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to answer question: {str(error)}"
        )

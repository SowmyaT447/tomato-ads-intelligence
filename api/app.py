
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
    answer: str
    value: str | None = None
    sql: str | None = None
    chart: dict[str, Any] | None = None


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

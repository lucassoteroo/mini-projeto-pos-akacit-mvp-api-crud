from datetime import datetime, timezone

from fastapi import FastAPI
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime


app = FastAPI(title="Tasks Micro-API")


@app.get("/health", response_model=HealthResponse, summary="Health check")
def health_check() -> HealthResponse:
    """Return service health status and current UTC timestamp."""
    return HealthResponse(status="ok", timestamp=datetime.now(timezone.utc))

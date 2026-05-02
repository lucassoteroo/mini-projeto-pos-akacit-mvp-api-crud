from datetime import datetime, timezone

from fastapi import FastAPI
from pydantic import BaseModel
from app.api.task_routes import router as tasks_router


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime


app = FastAPI(title="Tasks Micro-API")

# Register API routers
app.include_router(tasks_router)


@app.get("/health", response_model=HealthResponse, summary="Health check")
def health_check() -> HealthResponse:
    """Return service health status and current UTC timestamp."""
    return HealthResponse(status="ok", timestamp=datetime.now(timezone.utc))

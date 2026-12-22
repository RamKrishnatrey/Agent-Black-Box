"""FastAPI application entry point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.core.database import initialize_database

@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield

app = FastAPI(
    title="Agent Black Box API",
    description="Trace ingestion and observability API for AI agents.",
    version="0.1.0",
    lifespan=lifespan,
)

@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "agent-black-box-api"}

app.include_router(router)

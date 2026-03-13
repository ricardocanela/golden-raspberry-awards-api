"""FastAPI application - Golden Raspberry Awards (Worst Movie) API."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from app.csv_loader import load_movielist_into_db
from app.routers import producers


def _get_csv_path() -> Path:
    return Path(__file__).resolve().parent.parent / "Movielist.csv"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load CSV into the in-memory database on application startup."""
    load_movielist_into_db(_get_csv_path())
    yield


app = FastAPI(
    title="Golden Raspberry Awards - Worst Movie",
    description="API for reading nominees and winners of the Worst Movie category.",
    lifespan=lifespan,
)

app.include_router(producers.router)


@app.get("/health", tags=["health"])
def health():
    """Health check endpoint."""
    return {"status": "ok"}

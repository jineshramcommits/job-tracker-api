from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.routers import applications, auth

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Job Tracker API",
    description="Track job applications: auth, CRUD, filtering, search and stats. "
    "Built with FastAPI, SQLAlchemy and JWT.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(applications.router)


@app.get("/", tags=["health"])
def root():
    return {"status": "ok", "app": "/app", "docs": "/docs"}


@app.get("/health", tags=["health"])
def health():
    return {"status": "healthy"}


# Simple frontend (single-page vanilla JS) served by the API itself.
_frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
if _frontend_dir.is_dir():
    app.mount("/app", StaticFiles(directory=_frontend_dir, html=True), name="frontend")

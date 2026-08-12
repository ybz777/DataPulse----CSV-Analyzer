"""DataPulse FastAPI application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api import analysis, reports, upload
from app.database import init_db
from app.services.ingestion import IngestionError
from app.services.pipeline import ensure_data_dirs

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup."""
    ensure_data_dirs()
    init_db()
    yield


app = FastAPI(title="DataPulse", version="1.0.0", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")


@app.get("/")
def home(request: Request):
    """Render landing / upload page."""
    return templates.TemplateResponse(request, "index.html", {})


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


app.include_router(upload.router, tags=["upload"])
app.include_router(analysis.router, tags=["analysis"])
app.include_router(reports.router, tags=["reports"])


@app.exception_handler(IngestionError)
async def ingestion_error_handler(request: Request, exc: IngestionError):
    """Handle ingestion errors gracefully."""
    if request.url.path == "/upload":
        return templates.TemplateResponse(
            request,
            "index.html",
            {"error": exc.message},
            status_code=400,
        )
    return JSONResponse(status_code=400, content={"detail": exc.message})


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 errors."""
    if "text/html" in request.headers.get("accept", ""):
        return templates.TemplateResponse(
            request,
            "index.html",
            {"error": "Page not found."},
            status_code=404,
        )
    return JSONResponse(status_code=404, content={"detail": "Not found"})

"""CSV upload endpoint."""

from datetime import datetime

from fastapi import APIRouter, Depends, File, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.dataset import Dataset
from app.services.ingestion import IngestionError, load_csv, sanitize_filename, validate_upload
from app.services.pipeline import run_analysis, save_analysis, save_upload

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.post("/upload")
async def upload_csv(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Accept CSV upload, analyze, and redirect to dashboard."""
    if not file.filename:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"error": "No file selected."},
            status_code=400,
        )

    content = await file.read()
    safe_name = sanitize_filename(file.filename)

    try:
        validate_upload(safe_name, content)
        df = load_csv(content)
    except IngestionError as exc:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"error": exc.message},
            status_code=400,
        )

    # Create dataset record first to get ID.
    dataset = Dataset(
        filename=safe_name,
        row_count=len(df),
        column_count=len(df.columns),
        uploaded_at=datetime.utcnow(),
        quality_score=0.0,
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)

    try:
        save_upload(dataset.id, safe_name, content)
        analysis = run_analysis(df, safe_name)
        save_analysis(dataset.id, analysis)

        dataset.quality_score = analysis["quality"]["quality_score"]
        db.commit()
    except Exception:
        db.delete(dataset)
        db.commit()
        return templates.TemplateResponse(
            request,
            "index.html",
            {"error": "An error occurred while processing the file. Please try again."},
            status_code=500,
        )

    return RedirectResponse(
        url=f"/datasets/{dataset.id}",
        status_code=303,
    )

"""Dataset analysis API routes."""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.dataset import Dataset
from app.services.pipeline import load_analysis

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def _get_dataset_or_404(dataset_id: int, db: Session) -> Dataset:
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    return dataset


@router.get("/datasets/{dataset_id}")
def dataset_dashboard(
    request: Request,
    dataset_id: int,
    db: Session = Depends(get_db),
):
    """Render dataset dashboard."""
    dataset = _get_dataset_or_404(dataset_id, db)
    analysis = load_analysis(dataset_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found for dataset.")

    return templates.TemplateResponse(
        request,
        "dataset.html",
        {
            "dataset": dataset,
            "analysis": analysis,
            "profile": analysis["profile"],
            "quality": analysis["quality"],
            "statistics": analysis["statistics"],
            "anomalies": analysis["anomalies"],
            "recommendations": analysis["report"]["recommendations"],
        },
    )


@router.get("/api/datasets/{dataset_id}/analysis")
def get_analysis_json(
    dataset_id: int, db: Session = Depends(get_db)
) -> JSONResponse:
    """Return analysis as JSON."""
    _get_dataset_or_404(dataset_id, db)
    analysis = load_analysis(dataset_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return JSONResponse(content=analysis)

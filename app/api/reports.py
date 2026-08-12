"""Report routes."""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.dataset import Dataset
from app.services.pipeline import load_analysis

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/datasets/{dataset_id}/report")
def dataset_report(
    request: Request,
    dataset_id: int,
    db: Session = Depends(get_db),
):
    """Render full analysis report."""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    analysis = load_analysis(dataset_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found.")

    report = analysis["report"]

    return templates.TemplateResponse(
        request,
        "report.html",
        {
            "dataset": dataset,
            "report": report,
            "overview": report["overview"],
            "quality": report["quality"],
            "profile": report["profile"],
            "statistics": report["statistics"],
            "anomalies": report["anomalies"],
            "recommendations": report["recommendations"],
        },
    )

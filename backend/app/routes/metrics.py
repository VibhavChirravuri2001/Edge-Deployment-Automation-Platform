from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.services.metrics_service import get_deployment_metrics


router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/deployments", response_model=schemas.MetricsResponse)
def deployment_metrics(db: Session = Depends(get_db)):
    return get_deployment_metrics(db)

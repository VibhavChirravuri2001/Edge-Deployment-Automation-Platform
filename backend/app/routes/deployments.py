from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.services.deployment_service import create_deployment, retry_failed_deployment
from app.services.health_check_service import summarize_health
from app.services.rollback_service import rollback_deployment
from app.worker.deployment_worker import process_queued_deployment


router = APIRouter(prefix="/deployments", tags=["deployments"])


@router.post("", response_model=schemas.DeploymentQueued, status_code=202)
def start_deployment(
    payload: schemas.DeploymentCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    deployment = create_deployment(db, payload)
    db.commit()
    if payload.force_health_status:
        process_queued_deployment(db, deployment.id, payload.force_health_status)
        db.commit()
    else:
        background_tasks.add_task(_process_deployment_background, deployment.id)
    return {
        "deployment_id": deployment.id,
        "status": "queued",
        "message": "Deployment queued successfully",
    }


def _process_deployment_background(deployment_id: int):
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        process_queued_deployment(db, deployment_id)
        db.commit()
    finally:
        db.close()


@router.get("", response_model=list[schemas.DeploymentRead])
def list_deployments(db: Session = Depends(get_db)):
    return db.query(models.Deployment).order_by(models.Deployment.created_at.desc()).all()


@router.get("/{deployment_id}", response_model=schemas.DeploymentRead)
def get_deployment(deployment_id: int, db: Session = Depends(get_db)):
    deployment = db.get(models.Deployment, deployment_id)
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")
    return deployment


@router.get("/{deployment_id}/steps", response_model=list[schemas.DeploymentStepRead])
def get_deployment_steps(deployment_id: int, db: Session = Depends(get_db)):
    return (
        db.query(models.DeploymentStep)
        .filter(models.DeploymentStep.deployment_id == deployment_id)
        .order_by(models.DeploymentStep.step_order)
        .all()
    )


@router.get("/{deployment_id}/logs", response_model=list[schemas.DeploymentLogRead])
def get_deployment_logs(deployment_id: int, db: Session = Depends(get_db)):
    return (
        db.query(models.DeploymentLog)
        .filter(models.DeploymentLog.deployment_id == deployment_id)
        .order_by(models.DeploymentLog.created_at)
        .all()
    )


@router.get("/{deployment_id}/health", response_model=schemas.HealthResponse)
def get_deployment_health(deployment_id: int, db: Session = Depends(get_db)):
    deployment = db.get(models.Deployment, deployment_id)
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")
    checks = (
        db.query(models.HealthCheck)
        .filter(models.HealthCheck.deployment_id == deployment_id)
        .order_by(models.HealthCheck.created_at)
        .all()
    )
    return {
        "deployment_id": deployment_id,
        "environment": deployment.environment.name,
        "status": summarize_health(checks),
        "checks": [
            {
                "name": check.check_name,
                "value": check.observed_value,
                "threshold": check.threshold_value,
                "status": "failed" if check.status == "unhealthy" else "passed",
            }
            for check in checks
        ],
    }


@router.post("/{deployment_id}/retry", response_model=schemas.RetryResponse)
def retry_deployment(deployment_id: int, db: Session = Depends(get_db)):
    deployment = retry_failed_deployment(db, deployment_id)
    process_queued_deployment(db, deployment.id, "success")
    db.commit()
    return {
        "deployment_id": deployment.id,
        "status": "queued",
        "message": "Retry queued for failed deployment",
    }


@router.post("/{deployment_id}/rollback", response_model=schemas.RollbackResponse, status_code=202)
def rollback(deployment_id: int, payload: schemas.RollbackCreate, db: Session = Depends(get_db)):
    rollback_event = rollback_deployment(db, deployment_id, payload)
    db.commit()
    return {
        "rollback_id": rollback_event.id,
        "status": "queued",
        "message": "Rollback queued successfully",
    }

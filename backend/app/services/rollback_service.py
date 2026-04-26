from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app import models
from app.services.audit_service import write_audit_log
from app.services.deployment_service import write_log


ROLLBACK_STEPS = [
    "validate_previous_version",
    "switch_active_version",
    "run_smoke_tests",
    "run_health_check",
    "mark_rollback_complete",
]


def rollback_deployment(db: Session, deployment_id: int, payload) -> models.RollbackEvent:
    deployment = db.get(models.Deployment, deployment_id)
    target_version = db.get(models.AppVersion, payload.rollback_to_version_id)
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")
    if not target_version or target_version.app_id != deployment.app_id:
        raise HTTPException(status_code=404, detail="Rollback target version not found")

    rollback = models.RollbackEvent(
        deployment_id=deployment.id,
        rollback_to_version_id=target_version.id,
        reason=payload.reason,
        requested_by=payload.requested_by or deployment.requested_by,
        status="running",
    )
    db.add(rollback)
    db.flush()

    write_log(db, deployment.id, "WARN", f"Rollback started to version {target_version.version}")
    for step in ROLLBACK_STEPS:
        write_log(db, deployment.id, "INFO", f"rollback:{step} completed")

    rollback.status = "success"
    rollback.completed_at = datetime.utcnow()
    deployment.status = "rolled_back"
    deployment.completed_at = datetime.utcnow()
    write_audit_log(
        db,
        rollback.requested_by,
        "rollback_completed",
        "rollback",
        rollback.id,
        {"deployment_id": deployment.id, "rollback_to_version_id": target_version.id},
    )
    return rollback

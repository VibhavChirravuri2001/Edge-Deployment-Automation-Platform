from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app import models
from app.services.audit_service import write_audit_log
from app.services.health_check_service import run_health_check, summarize_health


DEPLOYMENT_STEPS = [
    "validate_config",
    "pull_artifact",
    "deploy_to_edge_nodes",
    "run_smoke_tests",
    "run_health_check",
    "mark_release_active",
]


def write_log(db: Session, deployment_id: int, level: str, message: str) -> models.DeploymentLog:
    log = models.DeploymentLog(deployment_id=deployment_id, level=level, message=message)
    db.add(log)
    db.flush()
    return log


def get_or_create_environment(db: Session, name: str) -> models.Environment:
    environment = db.query(models.Environment).filter(models.Environment.name == name).first()
    if environment:
        return environment

    environment = models.Environment(name=name, region=name if name.startswith("region-") else None)
    db.add(environment)
    db.flush()
    return environment


def create_deployment_steps(db: Session, deployment_id: int, only_failed: bool = False) -> list[models.DeploymentStep]:
    existing_steps = (
        db.query(models.DeploymentStep)
        .filter(models.DeploymentStep.deployment_id == deployment_id)
        .order_by(models.DeploymentStep.step_order)
        .all()
    )
    if existing_steps and not only_failed:
        return existing_steps

    if only_failed:
        steps_to_create = [
            step.step_name for step in existing_steps if step.status in {"failed", "pending", "skipped"}
        ]
        db.query(models.DeploymentStep).filter(models.DeploymentStep.deployment_id == deployment_id).delete()
    else:
        steps_to_create = DEPLOYMENT_STEPS

    steps = [
        models.DeploymentStep(
            deployment_id=deployment_id,
            step_name=step_name,
            step_order=index + 1,
            status="pending",
        )
        for index, step_name in enumerate(steps_to_create or DEPLOYMENT_STEPS)
    ]
    db.add_all(steps)
    db.flush()
    return steps


def create_deployment(db: Session, payload) -> models.Deployment:
    app = db.get(models.Application, payload.app_id)
    version = db.get(models.AppVersion, payload.version_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    if not version or version.app_id != app.id:
        raise HTTPException(status_code=404, detail="Version not found for application")

    environment = get_or_create_environment(db, payload.environment)
    deployment = models.Deployment(
        app_id=app.id,
        version_id=version.id,
        environment_id=environment.id,
        strategy=payload.strategy,
        requested_by=payload.requested_by,
        status="queued",
    )
    db.add(deployment)
    db.flush()
    create_deployment_steps(db, deployment.id)
    write_log(db, deployment.id, "INFO", "Deployment queued successfully")
    write_audit_log(
        db,
        payload.requested_by,
        "deployment_queued",
        "deployment",
        deployment.id,
        {"app_id": app.id, "version_id": version.id, "environment": environment.name},
    )
    return deployment


def process_deployment(db: Session, deployment_id: int, forced_health_status: str | None = None) -> models.Deployment:
    deployment = db.get(models.Deployment, deployment_id)
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")

    deployment.status = "running"
    deployment.started_at = deployment.started_at or datetime.utcnow()
    write_log(db, deployment.id, "INFO", f"Attempt {deployment.attempt_number} started")

    steps = (
        db.query(models.DeploymentStep)
        .filter(models.DeploymentStep.deployment_id == deployment.id)
        .order_by(models.DeploymentStep.step_order)
        .all()
    )

    for step in steps:
        step.status = "running"
        step.started_at = datetime.utcnow()
        db.flush()

        try:
            if step.step_name == "run_health_check":
                checks = run_health_check(db, deployment.id, forced_health_status)
                if summarize_health(checks) != "healthy":
                    raise RuntimeError("Health check failed")

            step.status = "success"
            step.completed_at = datetime.utcnow()
            write_log(db, deployment.id, "INFO", f"{step.step_name} completed")
        except Exception as error:
            step.status = "failed"
            step.error_message = str(error)
            step.completed_at = datetime.utcnow()
            deployment.status = "failed"
            deployment.completed_at = datetime.utcnow()
            write_log(db, deployment.id, "ERROR", f"{step.step_name} failed: {error}")
            write_audit_log(
                db,
                deployment.requested_by,
                "deployment_failed",
                "deployment",
                deployment.id,
                {"failed_step": step.step_name, "attempt_number": deployment.attempt_number},
            )
            return deployment

    deployment.status = "success"
    deployment.completed_at = datetime.utcnow()
    write_log(db, deployment.id, "INFO", "Deployment completed successfully")
    write_audit_log(
        db,
        deployment.requested_by,
        "deployment_succeeded",
        "deployment",
        deployment.id,
        {"attempt_number": deployment.attempt_number},
    )
    return deployment


def retry_failed_deployment(db: Session, deployment_id: int) -> models.Deployment:
    deployment = db.get(models.Deployment, deployment_id)
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")
    if deployment.status != "failed":
        raise HTTPException(status_code=400, detail="Only failed deployments can be retried")

    deployment.status = "queued"
    deployment.attempt_number += 1
    deployment.started_at = None
    deployment.completed_at = None
    db.query(models.HealthCheck).filter(models.HealthCheck.deployment_id == deployment.id).delete()
    create_deployment_steps(db, deployment.id, only_failed=True)
    write_log(db, deployment.id, "INFO", f"Retry queued for attempt {deployment.attempt_number}")
    write_audit_log(
        db,
        deployment.requested_by,
        "deployment_retry_queued",
        "deployment",
        deployment.id,
        {"attempt_number": deployment.attempt_number},
    )
    return deployment

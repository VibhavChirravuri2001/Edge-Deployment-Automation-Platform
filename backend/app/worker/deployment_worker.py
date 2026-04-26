from sqlalchemy.orm import Session

from app.services.deployment_service import process_deployment


def process_queued_deployment(
    db: Session,
    deployment_id: int,
    forced_health_status: str | None = None,
):
    return process_deployment(db, deployment_id, forced_health_status)

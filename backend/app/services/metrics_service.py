from sqlalchemy.orm import Session

from app import models


def get_deployment_metrics(db: Session) -> dict:
    deployments = db.query(models.Deployment).all()
    total = len(deployments)
    successful = sum(1 for deployment in deployments if deployment.status == "success")
    failed = sum(1 for deployment in deployments if deployment.status == "failed")
    rolled_back = sum(1 for deployment in deployments if deployment.status == "rolled_back")

    durations = [
        (deployment.completed_at - deployment.started_at).total_seconds()
        for deployment in deployments
        if deployment.started_at and deployment.completed_at
    ]
    average_duration = round(sum(durations) / len(durations), 2) if durations else 0.0

    return {
        "total_deployments": total,
        "successful_deployments": successful,
        "failed_deployments": failed,
        "rolled_back_deployments": rolled_back,
        "average_deployment_time_seconds": average_duration,
        "failure_rate": round(failed / total, 2) if total else 0.0,
    }

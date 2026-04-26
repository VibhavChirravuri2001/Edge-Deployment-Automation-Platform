import random

from sqlalchemy.orm import Session

from app import models


def run_health_check(
    db: Session,
    deployment_id: int,
    forced_status: str | None = None,
) -> list[models.HealthCheck]:
    if forced_status == "failed":
        latency_ms = 420
        error_rate = 0.03
    elif forced_status == "success":
        latency_ms = 118
        error_rate = 0.002
    else:
        latency_ms = random.randint(80, 500)
        error_rate = round(random.uniform(0, 0.05), 4)

    checks = [
        models.HealthCheck(
            deployment_id=deployment_id,
            check_name="latency_ms",
            observed_value=latency_ms,
            threshold_value=300,
            status="healthy" if latency_ms <= 300 else "unhealthy",
        ),
        models.HealthCheck(
            deployment_id=deployment_id,
            check_name="error_rate",
            observed_value=error_rate,
            threshold_value=0.01,
            status="healthy" if error_rate <= 0.01 else "unhealthy",
        ),
    ]
    db.add_all(checks)
    db.flush()
    return checks


def summarize_health(checks: list[models.HealthCheck]) -> str:
    if not checks:
        return "warning"
    return "healthy" if all(check.status == "healthy" for check in checks) else "unhealthy"

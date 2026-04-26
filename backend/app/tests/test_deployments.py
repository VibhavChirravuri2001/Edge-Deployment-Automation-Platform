from app.database import SessionLocal
from app.models import AuditLog


def test_start_deployment(client, seeded_app):
    response = client.post(
        "/deployments",
        json={
            "app_id": seeded_app["app"]["id"],
            "version_id": seeded_app["version"]["id"],
            "environment": "staging",
            "strategy": "staged",
            "requested_by": "vibhav",
            "force_health_status": "success",
        },
    )

    assert response.status_code == 202
    deployment = client.get(f"/deployments/{response.json()['deployment_id']}").json()
    assert deployment["status"] == "success"


def test_deployment_steps_created(client, seeded_app):
    response = client.post(
        "/deployments",
        json={
            "app_id": seeded_app["app"]["id"],
            "version_id": seeded_app["version"]["id"],
            "environment": "dev",
            "strategy": "staged",
            "requested_by": "vibhav",
            "force_health_status": "success",
        },
    )

    steps = client.get(f"/deployments/{response.json()['deployment_id']}/steps").json()

    assert [step["step_name"] for step in steps] == [
        "validate_config",
        "pull_artifact",
        "deploy_to_edge_nodes",
        "run_smoke_tests",
        "run_health_check",
        "mark_release_active",
    ]
    assert all(step["status"] == "success" for step in steps)


def test_health_check_failure_marks_deployment_failed(client, failed_deployment):
    deployment_id = failed_deployment["deployment_id"]

    deployment = client.get(f"/deployments/{deployment_id}").json()
    health = client.get(f"/deployments/{deployment_id}/health").json()

    assert deployment["status"] == "failed"
    assert health["status"] == "unhealthy"
    assert any(check["status"] == "failed" for check in health["checks"])


def test_retry_failed_deployment(client, failed_deployment):
    response = client.post(f"/deployments/{failed_deployment['deployment_id']}/retry")

    deployment = client.get(f"/deployments/{failed_deployment['deployment_id']}").json()
    health = client.get(f"/deployments/{failed_deployment['deployment_id']}/health").json()

    assert response.status_code == 200
    assert deployment["attempt_number"] == 2
    assert deployment["status"] == "success"
    assert health["status"] == "healthy"


def test_deployment_logs(client, seeded_app):
    response = client.post(
        "/deployments",
        json={
            "app_id": seeded_app["app"]["id"],
            "version_id": seeded_app["version"]["id"],
            "environment": "prod",
            "strategy": "staged",
            "requested_by": "vibhav",
            "force_health_status": "success",
        },
    )

    logs = client.get(f"/deployments/{response.json()['deployment_id']}/logs").json()

    assert any("Deployment queued successfully" in log["message"] for log in logs)
    assert any("Deployment completed successfully" in log["message"] for log in logs)


def test_audit_log_written_for_deployment(client, seeded_app):
    response = client.post(
        "/deployments",
        json={
            "app_id": seeded_app["app"]["id"],
            "version_id": seeded_app["version"]["id"],
            "environment": "staging",
            "strategy": "staged",
            "requested_by": "vibhav",
            "force_health_status": "success",
        },
    )

    db = SessionLocal()
    try:
        audit_logs = db.query(AuditLog).filter(AuditLog.entity_id == response.json()["deployment_id"]).all()
        actions = {entry.action for entry in audit_logs}
    finally:
        db.close()

    assert "deployment_queued" in actions
    assert "deployment_succeeded" in actions

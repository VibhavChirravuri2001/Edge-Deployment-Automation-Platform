def test_rollback_creates_rollback_event(client, failed_deployment, seeded_app):
    response = client.post(
        f"/deployments/{failed_deployment['deployment_id']}/rollback",
        json={
            "rollback_to_version_id": seeded_app["previous_version"]["id"],
            "reason": "Health check failed due to elevated error rate",
            "requested_by": "vibhav",
        },
    )

    deployment = client.get(f"/deployments/{failed_deployment['deployment_id']}").json()
    logs = client.get(f"/deployments/{failed_deployment['deployment_id']}/logs").json()

    assert response.status_code == 202
    assert response.json()["rollback_id"] > 0
    assert deployment["status"] == "rolled_back"
    assert any("Rollback started" in log["message"] for log in logs)

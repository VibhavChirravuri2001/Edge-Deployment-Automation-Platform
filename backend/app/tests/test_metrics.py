def test_metrics_return_success_and_failure_rates(client, seeded_app):
    for forced_status in ["success", "failed"]:
        client.post(
            "/deployments",
            json={
                "app_id": seeded_app["app"]["id"],
                "version_id": seeded_app["version"]["id"],
                "environment": "staging",
                "strategy": "staged",
                "requested_by": "vibhav",
                "force_health_status": forced_status,
            },
        )

    response = client.get("/metrics/deployments")

    assert response.status_code == 200
    assert response.json()["total_deployments"] == 2
    assert response.json()["successful_deployments"] == 1
    assert response.json()["failed_deployments"] == 1
    assert response.json()["failure_rate"] == 0.5

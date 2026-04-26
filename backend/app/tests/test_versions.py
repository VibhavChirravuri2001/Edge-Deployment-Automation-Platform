def test_create_version(client):
    app_response = client.post(
        "/apps",
        json={"name": "config-router", "owner": "edge-team", "description": "Routes edge config"},
    )

    response = client.post(
        f"/apps/{app_response.json()['id']}/versions",
        json={
            "version": "1.0.0",
            "release_notes": "Initial release",
            "artifact_url": "docker://config-router:1.0.0",
        },
    )

    assert response.status_code == 201
    assert response.json()["status"] == "created"
    assert response.json()["version"] == "1.0.0"

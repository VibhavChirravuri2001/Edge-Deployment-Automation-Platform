def test_create_application(client):
    response = client.post(
        "/apps",
        json={
            "name": "image-optimizer-cloudlet",
            "owner": "platform-team",
            "description": "Optimizes image delivery rules at edge locations",
        },
    )

    assert response.status_code == 201
    assert response.json()["name"] == "image-optimizer-cloudlet"
    assert response.json()["status"] == "active"


def test_create_duplicate_application_fails(client):
    payload = {
        "name": "image-optimizer-cloudlet",
        "owner": "platform-team",
        "description": "Optimizes image delivery rules at edge locations",
    }
    client.post("/apps", json=payload)

    response = client.post("/apps", json=payload)

    assert response.status_code == 409

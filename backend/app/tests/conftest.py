import os
import sys
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_edge_deployment.db"
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app


TEST_DATABASE_URL = "sqlite:///./test_edge_deployment.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def seeded_app(client):
    app_response = client.post(
        "/apps",
        json={
            "name": "image-optimizer-cloudlet",
            "owner": "platform-team",
            "description": "Optimizes image delivery rules at edge locations",
        },
    )
    version_response = client.post(
        f"/apps/{app_response.json()['id']}/versions",
        json={
            "version": "1.1.0",
            "release_notes": "Adds cache rule validation and faster config parsing",
            "artifact_url": "docker://image-optimizer-cloudlet:1.1.0",
        },
    )
    previous_version_response = client.post(
        f"/apps/{app_response.json()['id']}/versions",
        json={
            "version": "1.0.0",
            "release_notes": "Initial release",
            "artifact_url": "docker://image-optimizer-cloudlet:1.0.0",
        },
    )
    return {
        "app": app_response.json(),
        "version": version_response.json(),
        "previous_version": previous_version_response.json(),
    }


@pytest.fixture
def failed_deployment(client, seeded_app):
    response = client.post(
        "/deployments",
        json={
            "app_id": seeded_app["app"]["id"],
            "version_id": seeded_app["version"]["id"],
            "environment": "staging",
            "strategy": "staged",
            "requested_by": "vibhav",
            "force_health_status": "failed",
        },
    )
    return response.json()

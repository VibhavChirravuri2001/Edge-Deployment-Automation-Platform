from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class ApplicationCreate(BaseModel):
    name: str
    owner: str
    description: str | None = None


class ApplicationRead(ApplicationCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    created_at: datetime


class VersionCreate(BaseModel):
    version: str
    release_notes: str | None = None
    artifact_url: str


class VersionRead(VersionCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    app_id: int
    status: str
    created_at: datetime


class EnvironmentCreate(BaseModel):
    name: str
    region: str | None = None


class EnvironmentRead(EnvironmentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    created_at: datetime


class DeploymentCreate(BaseModel):
    app_id: int
    version_id: int
    environment: str
    strategy: str = "staged"
    requested_by: str
    force_health_status: str | None = None


class DeploymentQueued(BaseModel):
    deployment_id: int
    status: str
    message: str


class DeploymentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    app_id: int
    version_id: int
    environment_id: int
    strategy: str
    status: str
    attempt_number: int
    requested_by: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime


class DeploymentStepRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    deployment_id: int
    step_name: str
    step_order: int
    status: str
    error_message: str | None
    started_at: datetime | None
    completed_at: datetime | None


class HealthCheckRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    deployment_id: int
    check_name: str
    observed_value: float | None
    threshold_value: float | None
    status: str | None
    created_at: datetime


class HealthResponse(BaseModel):
    deployment_id: int
    environment: str
    status: str
    checks: list[dict[str, Any]]


class DeploymentLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    deployment_id: int
    level: str | None
    message: str | None
    created_at: datetime


class RetryResponse(BaseModel):
    deployment_id: int
    status: str
    message: str


class RollbackCreate(BaseModel):
    rollback_to_version_id: int
    reason: str
    requested_by: str | None = None


class RollbackResponse(BaseModel):
    rollback_id: int
    status: str
    message: str


class MetricsResponse(BaseModel):
    total_deployments: int
    successful_deployments: int
    failed_deployments: int
    rolled_back_deployments: int
    average_deployment_time_seconds: float
    failure_rate: float

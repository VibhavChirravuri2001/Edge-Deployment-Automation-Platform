from datetime import datetime

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    owner = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(String(50), default="active", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    versions = relationship("AppVersion", back_populates="application")
    deployments = relationship("Deployment", back_populates="application")


class AppVersion(Base):
    __tablename__ = "app_versions"
    __table_args__ = (UniqueConstraint("app_id", "version", name="uq_app_version"),)

    id = Column(Integer, primary_key=True, index=True)
    app_id = Column(Integer, ForeignKey("applications.id"), nullable=False, index=True)
    version = Column(String(100), nullable=False)
    release_notes = Column(Text)
    artifact_url = Column(Text, nullable=False)
    status = Column(String(50), default="created", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    application = relationship("Application", back_populates="versions")
    deployments = relationship("Deployment", back_populates="version")


class Environment(Base):
    __tablename__ = "environments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    region = Column(String(100))
    status = Column(String(50), default="active", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    deployments = relationship("Deployment", back_populates="environment")


class Deployment(Base):
    __tablename__ = "deployments"

    id = Column(Integer, primary_key=True, index=True)
    app_id = Column(Integer, ForeignKey("applications.id"), nullable=False, index=True)
    version_id = Column(Integer, ForeignKey("app_versions.id"), nullable=False, index=True)
    environment_id = Column(Integer, ForeignKey("environments.id"), nullable=False, index=True)
    strategy = Column(String(50), default="staged", nullable=False)
    status = Column(String(50), default="queued", nullable=False, index=True)
    attempt_number = Column(Integer, default=1, nullable=False)
    requested_by = Column(String(255))
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    application = relationship("Application", back_populates="deployments")
    version = relationship("AppVersion", back_populates="deployments")
    environment = relationship("Environment", back_populates="deployments")
    steps = relationship("DeploymentStep", back_populates="deployment", cascade="all, delete-orphan")
    health_checks = relationship("HealthCheck", back_populates="deployment", cascade="all, delete-orphan")
    logs = relationship("DeploymentLog", back_populates="deployment", cascade="all, delete-orphan")
    rollbacks = relationship("RollbackEvent", back_populates="deployment", cascade="all, delete-orphan")


class DeploymentStep(Base):
    __tablename__ = "deployment_steps"

    id = Column(Integer, primary_key=True, index=True)
    deployment_id = Column(Integer, ForeignKey("deployments.id"), nullable=False, index=True)
    step_name = Column(String(100), nullable=False)
    step_order = Column(Integer, nullable=False)
    status = Column(String(50), default="pending", nullable=False)
    error_message = Column(Text)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    deployment = relationship("Deployment", back_populates="steps")


class HealthCheck(Base):
    __tablename__ = "health_checks"

    id = Column(Integer, primary_key=True, index=True)
    deployment_id = Column(Integer, ForeignKey("deployments.id"), nullable=False, index=True)
    check_name = Column(String(100), nullable=False)
    observed_value = Column(Float)
    threshold_value = Column(Float)
    status = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    deployment = relationship("Deployment", back_populates="health_checks")


class RollbackEvent(Base):
    __tablename__ = "rollback_events"

    id = Column(Integer, primary_key=True, index=True)
    deployment_id = Column(Integer, ForeignKey("deployments.id"), nullable=False, index=True)
    rollback_to_version_id = Column(Integer, ForeignKey("app_versions.id"), nullable=False)
    reason = Column(Text)
    status = Column(String(50), default="queued", nullable=False)
    requested_by = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime)

    deployment = relationship("Deployment", back_populates="rollbacks")
    rollback_to_version = relationship("AppVersion")


class DeploymentLog(Base):
    __tablename__ = "deployment_logs"

    id = Column(Integer, primary_key=True, index=True)
    deployment_id = Column(Integer, ForeignKey("deployments.id"), nullable=False, index=True)
    level = Column(String(50))
    message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    deployment = relationship("Deployment", back_populates="logs")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor = Column(String(255))
    action = Column(String(100))
    entity_type = Column(String(100))
    entity_id = Column(Integer)
    metadata_json = Column("metadata", JSON)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

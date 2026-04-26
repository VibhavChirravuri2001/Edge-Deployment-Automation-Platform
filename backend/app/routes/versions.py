from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.services.audit_service import write_audit_log


router = APIRouter(prefix="/apps/{app_id}/versions", tags=["versions"])


@router.post("", response_model=schemas.VersionRead, status_code=201)
def create_version(app_id: int, payload: schemas.VersionCreate, db: Session = Depends(get_db)):
    if not db.get(models.Application, app_id):
        raise HTTPException(status_code=404, detail="Application not found")

    version = models.AppVersion(app_id=app_id, **payload.model_dump())
    db.add(version)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Version already exists for application") from exc

    write_audit_log(db, "release-manager", "version_created", "version", version.id, {"app_id": app_id})
    db.commit()
    db.refresh(version)
    return version


@router.get("", response_model=list[schemas.VersionRead])
def list_versions(app_id: int, db: Session = Depends(get_db)):
    if not db.get(models.Application, app_id):
        raise HTTPException(status_code=404, detail="Application not found")
    return (
        db.query(models.AppVersion)
        .filter(models.AppVersion.app_id == app_id)
        .order_by(models.AppVersion.created_at.desc())
        .all()
    )

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db


router = APIRouter(prefix="/environments", tags=["environments"])


@router.post("", response_model=schemas.EnvironmentRead, status_code=201)
def create_environment(payload: schemas.EnvironmentCreate, db: Session = Depends(get_db)):
    environment = models.Environment(**payload.model_dump())
    db.add(environment)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Environment already exists") from exc
    db.refresh(environment)
    return environment


@router.get("", response_model=list[schemas.EnvironmentRead])
def list_environments(db: Session = Depends(get_db)):
    return db.query(models.Environment).order_by(models.Environment.name).all()

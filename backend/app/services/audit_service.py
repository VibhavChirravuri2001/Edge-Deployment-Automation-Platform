from sqlalchemy.orm import Session

from app import models


def write_audit_log(
    db: Session,
    actor: str | None,
    action: str,
    entity_type: str,
    entity_id: int,
    metadata: dict | None = None,
) -> models.AuditLog:
    entry = models.AuditLog(
        actor=actor or "system",
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        metadata_json=metadata or {},
    )
    db.add(entry)
    db.flush()
    return entry

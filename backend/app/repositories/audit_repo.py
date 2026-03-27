from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def create_log(
    db: Session,
    process_id: uuid.UUID,
    action: str,
    details: Optional[Dict[str, Any]] = None,
) -> AuditLog:
    log = AuditLog(process_id=process_id, action=action, details=details)
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def get_by_process(db: Session, process_id: uuid.UUID) -> List[AuditLog]:
    return (
        db.query(AuditLog)
        .filter(AuditLog.process_id == process_id)
        .order_by(AuditLog.created_at.desc())
        .all()
    )

from __future__ import annotations

import uuid
from typing import Any, Optional

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.repositories import audit_repo


def log_event(
    db: Session,
    process_id: uuid.UUID,
    action: str,
    details: Optional[dict[str, Any]] = None,
) -> AuditLog:
    """Create an audit log entry for a process event.

    Args:
        db: SQLAlchemy session.
        process_id: UUID of the process being acted upon.
        action: A short action identifier (e.g. 'processo_criado').
        details: Optional JSON-serialisable dict with contextual information.

    Returns:
        The persisted AuditLog model instance.
    """
    return audit_repo.create_log(db, process_id, action, details)


def get_process_audit(db: Session, process_id: uuid.UUID) -> list[AuditLog]:
    """Return all audit log entries for a process, newest first.

    Args:
        db: SQLAlchemy session.
        process_id: UUID of the process.

    Returns:
        List of AuditLog instances ordered by created_at descending.
    """
    return audit_repo.get_by_process(db, process_id)

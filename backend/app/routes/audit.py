from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.audit.audit_service import get_process_audit
from app.database import get_db
from app.repositories import process_repo
from app.schemas.audit_log import AuditLogOut

router = APIRouter(tags=["auditoria"])


@router.get(
    "/processos/{process_id}/auditoria",
    response_model=list[AuditLogOut],
)
def list_audit_logs(process_id: uuid.UUID, db: Session = Depends(get_db)):
    """Return all audit log entries for a process, newest first."""
    process = process_repo.get_by_id(db, process_id)
    if not process:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Process {process_id} not found",
        )

    logs = get_process_audit(db, process_id)
    return [AuditLogOut.model_validate(log) for log in logs]

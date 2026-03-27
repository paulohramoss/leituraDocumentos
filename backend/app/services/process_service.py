from __future__ import annotations

import random
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.models.process import Process
from app.repositories import audit_repo, process_repo
from app.schemas.process import ProcessCreate, ProcessUpdate


def generate_protocol() -> str:
    """Generate a unique protocol number in format TAB-YYYYMMDD-XXXXX."""
    today = datetime.utcnow().strftime("%Y%m%d")
    suffix = str(random.randint(10000, 99999))
    return f"TAB-{today}-{suffix}"


def create_process(db: Session, data: ProcessCreate) -> Process:
    """Create a new process, generating a protocol number if not provided."""
    protocol = data.protocol_number
    if not protocol:
        # Generate unique protocol, retry on collision
        for _ in range(5):
            candidate = generate_protocol()
            if not process_repo.get_by_protocol(db, candidate):
                protocol = candidate
                break
        else:
            protocol = generate_protocol()

    process_data: dict[str, Any] = {
        "protocol_number": protocol,
        "applicant_name": data.applicant_name,
        "act_type": data.act_type,
        "notes": data.notes,
    }

    process = process_repo.create(db, process_data)

    audit_repo.create_log(
        db,
        process.id,
        "processo_criado",
        {
            "protocol_number": protocol,
            "applicant_name": data.applicant_name,
            "act_type": data.act_type,
        },
    )

    return process


def update_process(
    db: Session, process_id: uuid.UUID, data: ProcessUpdate
) -> Process | None:
    """Update process fields."""
    update_data = data.model_dump(exclude_unset=True)
    if not update_data:
        return process_repo.get_by_id(db, process_id)

    process = process_repo.update(db, process_id, update_data)
    if process:
        audit_repo.create_log(
            db,
            process_id,
            "status_alterado",
            {"updated_fields": list(update_data.keys())},
        )
    return process


def get_processes(db: Session, skip: int = 0, limit: int = 100) -> list[Process]:
    """Return paginated list of processes."""
    return process_repo.get_all(db, skip=skip, limit=limit)


def get_process_detail(db: Session, process_id: uuid.UUID) -> Process | None:
    """Return a process with all related entities loaded."""
    return process_repo.get_by_id(db, process_id)

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.document import Document
from app.models.process import Process


def get_all(db: Session, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
    """Return processes with document counts."""
    results = (
        db.query(Process, func.count(Document.id).label("documents_count"))
        .outerjoin(Document, Document.process_id == Process.id)
        .group_by(Process.id)
        .order_by(Process.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    items = []
    for process, count in results:
        process.documents_count = count
        items.append(process)
    return items


def get_by_id(db: Session, process_id: uuid.UUID) -> Optional[Process]:
    """Return process by id with all relations loaded."""
    return (
        db.query(Process)
        .options(
            joinedload(Process.documents).joinedload(Document.extracted_fields),
            joinedload(Process.rule_results),
            joinedload(Process.audit_logs),
            joinedload(Process.manual_reviews),
        )
        .filter(Process.id == process_id)
        .first()
    )


def get_by_protocol(db: Session, protocol_number: str) -> Optional[Process]:
    return db.query(Process).filter(Process.protocol_number == protocol_number).first()


def create(db: Session, process_data: Dict[str, Any]) -> Process:
    process = Process(**process_data)
    db.add(process)
    db.commit()
    db.refresh(process)
    return process


def update(
    db: Session, process_id: uuid.UUID, update_data: Dict[str, Any]
) -> Optional[Process]:
    process = db.query(Process).filter(Process.id == process_id).first()
    if not process:
        return None
    for key, value in update_data.items():
        setattr(process, key, value)
    db.commit()
    db.refresh(process)
    return process


def delete(db: Session, process_id: uuid.UUID) -> bool:
    process = db.query(Process).filter(Process.id == process_id).first()
    if not process:
        return False
    db.delete(process)
    db.commit()
    return True

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session, joinedload

from app.models.document import Document
from app.models.extracted_field import ExtractedField


def get_by_process(db: Session, process_id: uuid.UUID) -> List[Document]:
    return (
        db.query(Document)
        .options(joinedload(Document.extracted_fields))
        .filter(Document.process_id == process_id)
        .all()
    )


def get_by_id(db: Session, doc_id: uuid.UUID) -> Optional[Document]:
    return (
        db.query(Document)
        .options(joinedload(Document.extracted_fields))
        .filter(Document.id == doc_id)
        .first()
    )


def create(db: Session, doc_data: Dict[str, Any]) -> Document:
    document = Document(**doc_data)
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def update(
    db: Session, doc_id: uuid.UUID, update_data: Dict[str, Any]
) -> Optional[Document]:
    document = db.query(Document).filter(Document.id == doc_id).first()
    if not document:
        return None
    for key, value in update_data.items():
        setattr(document, key, value)
    db.commit()
    db.refresh(document)
    return document


def delete(db: Session, doc_id: uuid.UUID) -> bool:
    document = db.query(Document).filter(Document.id == doc_id).first()
    if not document:
        return False
    db.delete(document)
    db.commit()
    return True


def create_extracted_field(
    db: Session, field_data: Dict[str, Any]
) -> ExtractedField:
    field = ExtractedField(**field_data)
    db.add(field)
    db.commit()
    db.refresh(field)
    return field

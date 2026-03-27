from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path
from typing import Any

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.extracted_field import ExtractedField
from app.repositories import audit_repo, document_repo
from app.services.classification_service import classify_document
from app.services.extraction_service import extract_fields, extract_text_from_file


def save_upload(
    db: Session,
    process_id: uuid.UUID,
    file: UploadFile,
    upload_dir: str,
) -> Document:
    """Save an uploaded file, classify it and extract fields.

    Returns the created Document model instance.
    """
    # Determine destination path
    dest_dir = Path(upload_dir) / str(process_id)
    dest_dir.mkdir(parents=True, exist_ok=True)

    # Use original filename, sanitise slightly
    safe_name = _safe_filename(file.filename or "upload")
    dest_path = dest_dir / safe_name

    # If file already exists append a suffix to avoid collision
    if dest_path.exists():
        stem = dest_path.stem
        suffix = dest_path.suffix
        dest_path = dest_dir / f"{stem}_{uuid.uuid4().hex[:6]}{suffix}"

    # Persist file to disk
    with dest_path.open("wb") as fh:
        shutil.copyfileobj(file.file, fh)

    mime_type = file.content_type or _guess_mime(dest_path.name)

    # Create the DB record first (minimal data)
    doc_data: dict[str, Any] = {
        "process_id": process_id,
        "file_name": dest_path.name,
        "file_path": str(dest_path),
        "mime_type": mime_type,
        "legibility_status": "pendente",
    }
    document = document_repo.create(db, doc_data)

    # Extract text + legibility
    try:
        text, legibility = extract_text_from_file(str(dest_path))
    except Exception:
        text, legibility = "", "ilegivel"

    # Classify document
    detected_type = classify_document(dest_path.name, text)

    # Update document record
    document_repo.update(
        db,
        document.id,
        {
            "text_content": text,
            "legibility_status": legibility,
            "detected_type": detected_type,
        },
    )

    # Extract and save fields
    if text:
        raw_fields = extract_fields(text)
        for raw in raw_fields:
            ef = ExtractedField(
                document_id=document.id,
                field_name=raw["field_name"],
                field_value=raw["field_value"],
                confidence=raw.get("confidence", 0.0),
                source_fragment=raw.get("source_fragment"),
            )
            db.add(ef)
        db.commit()

    # Audit log
    audit_repo.create_log(
        db,
        process_id,
        "documento_enviado",
        {
            "document_id": str(document.id),
            "file_name": dest_path.name,
            "detected_type": detected_type,
            "legibility_status": legibility,
        },
    )

    # Return fresh document with relations
    refreshed = document_repo.get_by_id(db, document.id)
    return refreshed  # type: ignore[return-value]


def delete_document(db: Session, doc_id: uuid.UUID) -> bool:
    """Delete a document record and its file from disk."""
    document = document_repo.get_by_id(db, doc_id)
    if not document:
        return False

    # Remove file
    try:
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
    except OSError:
        pass  # Best-effort deletion

    return document_repo.delete(db, doc_id)


def get_documents(db: Session, process_id: uuid.UUID) -> list[Document]:
    """Return all documents for a process."""
    return document_repo.get_by_process(db, process_id)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_MIME_MAP = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".tiff": "image/tiff",
    ".tif": "image/tiff",
}


def _guess_mime(file_name: str) -> str:
    ext = Path(file_name).suffix.lower()
    return _MIME_MAP.get(ext, "application/octet-stream")


def _safe_filename(name: str) -> str:
    """Remove path separators from a filename."""
    return Path(name).name.replace("/", "_").replace("\\", "_") or "upload"

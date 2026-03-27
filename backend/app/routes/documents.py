from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.schemas.document import DocumentOut
from app.services import document_service

router = APIRouter(tags=["documentos"])


@router.get("/processos/{process_id}/documentos", response_model=list[DocumentOut])
def list_documents(process_id: uuid.UUID, db: Session = Depends(get_db)):
    """List all documents for a process."""
    docs = document_service.get_documents(db, process_id)
    return [DocumentOut.model_validate(d) for d in docs]


@router.post(
    "/processos/{process_id}/documentos",
    response_model=DocumentOut,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    process_id: uuid.UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Upload a document to a process."""
    from app.repositories import process_repo

    # Validate process exists
    process = process_repo.get_by_id(db, process_id)
    if not process:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Process {process_id} not found",
        )

    # Validate file extension
    filename = file.filename or ""
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"File extension '{ext}' is not allowed. "
                f"Allowed: {settings.ALLOWED_EXTENSIONS}"
            ),
        )

    # Validate file size
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    if size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=(
                f"File size {size} bytes exceeds maximum "
                f"{settings.MAX_FILE_SIZE} bytes."
            ),
        )

    try:
        document = document_service.save_upload(
            db, process_id, file, settings.UPLOAD_DIR
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save document: {exc}",
        ) from exc

    return DocumentOut.model_validate(document)


@router.delete("/documentos/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(doc_id: uuid.UUID, db: Session = Depends(get_db)):
    """Delete a document by ID."""
    deleted = document_service.delete_document(db, doc_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {doc_id} not found",
        )

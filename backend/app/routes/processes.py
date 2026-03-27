from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.manual_review import ManualReview
from app.repositories import audit_repo
from app.schemas.manual_review import ManualReviewCreate, ManualReviewOut
from app.schemas.process import ProcessCreate, ProcessListItem, ProcessOut, ProcessUpdate
from app.services import process_service

router = APIRouter(prefix="/processos", tags=["processos"])


@router.get("", response_model=list[ProcessListItem])
def list_processes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """List all processes with pagination."""
    processes = process_service.get_processes(db, skip=skip, limit=limit)
    items = []
    for p in processes:
        items.append(
            ProcessListItem(
                id=p.id,
                protocol_number=p.protocol_number,
                applicant_name=p.applicant_name,
                status=p.status,
                act_type=p.act_type,
                created_at=p.created_at,
                updated_at=p.updated_at,
                documents_count=getattr(p, "documents_count", 0),
            )
        )
    return items


@router.post("", response_model=ProcessOut, status_code=status.HTTP_201_CREATED)
def create_process(data: ProcessCreate, db: Session = Depends(get_db)):
    """Create a new process."""
    try:
        process = process_service.create_process(db, data)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    # Reload with relations
    process = process_service.get_process_detail(db, process.id)
    out = _to_process_out(process)
    return out


@router.get("/{process_id}", response_model=ProcessOut)
def get_process(process_id: uuid.UUID, db: Session = Depends(get_db)):
    """Get a single process with full details."""
    process = process_service.get_process_detail(db, process_id)
    if not process:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Process {process_id} not found",
        )
    return _to_process_out(process)


@router.put("/{process_id}", response_model=ProcessOut)
def update_process(
    process_id: uuid.UUID,
    data: ProcessUpdate,
    db: Session = Depends(get_db),
):
    """Update process fields."""
    process = process_service.update_process(db, process_id, data)
    if not process:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Process {process_id} not found",
        )
    process = process_service.get_process_detail(db, process_id)
    return _to_process_out(process)


@router.delete("/{process_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_process(process_id: uuid.UUID, db: Session = Depends(get_db)):
    """Delete a process and all its documents."""
    from app.repositories import process_repo

    deleted = process_repo.delete(db, process_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Process {process_id} not found",
        )


@router.post(
    "/{process_id}/revisao",
    response_model=ManualReviewOut,
    status_code=status.HTTP_201_CREATED,
)
def manual_review(
    process_id: uuid.UUID,
    data: ManualReviewCreate,
    db: Session = Depends(get_db),
):
    """Register a manual review decision for a process."""
    # Verify process exists
    process = process_service.get_process_detail(db, process_id)
    if not process:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Process {process_id} not found",
        )

    review = ManualReview(
        process_id=process_id,
        reviewer_name=data.reviewer_name,
        notes=data.notes,
        final_status=data.final_status,
    )
    db.add(review)

    # Update process status
    process.status = data.final_status
    db.add(process)
    db.commit()
    db.refresh(review)

    audit_repo.create_log(
        db,
        process_id,
        "revisao_manual",
        {
            "reviewer_name": data.reviewer_name,
            "final_status": data.final_status,
        },
    )

    return ManualReviewOut.model_validate(review)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _to_process_out(process) -> ProcessOut:
    return ProcessOut(
        id=process.id,
        protocol_number=process.protocol_number,
        applicant_name=process.applicant_name,
        act_type=process.act_type,
        status=process.status,
        created_at=process.created_at,
        updated_at=process.updated_at,
        notes=process.notes,
        documents=process.documents,
        rule_results=process.rule_results,
        documents_count=len(process.documents),
    )

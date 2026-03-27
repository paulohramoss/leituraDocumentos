from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.analysis import AnalysisResultOut
from app.services import analysis_service

router = APIRouter(tags=["analise"])


@router.post(
    "/processos/{process_id}/analisar",
    response_model=AnalysisResultOut,
    status_code=status.HTTP_200_OK,
)
def run_analysis(process_id: uuid.UUID, db: Session = Depends(get_db)):
    """Run document analysis for a process.

    Extracts text, classifies documents, applies business rules and returns
    a structured analysis result.
    """
    try:
        result = analysis_service.run_analysis(db, process_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {exc}",
        ) from exc

    return AnalysisResultOut(**result)


@router.get(
    "/processos/{process_id}/resultado",
    response_model=AnalysisResultOut,
)
def get_analysis_result(process_id: uuid.UUID, db: Session = Depends(get_db)):
    """Return the last stored analysis result for a process without re-running."""
    try:
        result = analysis_service.get_last_analysis(db, process_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve analysis: {exc}",
        ) from exc

    return AnalysisResultOut(**result)

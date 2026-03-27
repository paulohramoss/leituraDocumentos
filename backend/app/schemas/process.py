from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.schemas.document import DocumentOut
from app.schemas.rule_result import RuleResultOut


class ProcessCreate(BaseModel):
    protocol_number: Optional[str] = None
    applicant_name: str
    act_type: str = "Procuração"
    notes: Optional[str] = None


class ProcessUpdate(BaseModel):
    applicant_name: Optional[str] = None
    act_type: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None
    protocol_number: Optional[str] = None


class ProcessListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    protocol_number: str
    applicant_name: str
    status: str
    act_type: str
    created_at: datetime
    updated_at: datetime
    documents_count: int = 0


class ProcessOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    protocol_number: str
    applicant_name: str
    act_type: str
    status: str
    created_at: datetime
    updated_at: datetime
    notes: Optional[str] = None
    documents: List[DocumentOut] = []
    rule_results: List[RuleResultOut] = []
    documents_count: int = 0

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ManualReviewCreate(BaseModel):
    reviewer_name: str
    notes: Optional[str] = None
    final_status: str


class ManualReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    process_id: uuid.UUID
    reviewer_name: str
    notes: Optional[str] = None
    reviewed_at: datetime
    final_status: str

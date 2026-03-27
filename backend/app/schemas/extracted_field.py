from __future__ import annotations

import uuid
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ExtractedFieldOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    document_id: uuid.UUID
    field_name: str
    field_value: str
    confidence: float
    source_fragment: Optional[str] = None

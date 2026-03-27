from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from app.schemas.extracted_field import ExtractedFieldOut


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    process_id: uuid.UUID
    file_name: str
    file_path: str
    mime_type: str
    uploaded_at: datetime
    detected_type: Optional[str] = None
    text_content: Optional[str] = None
    legibility_status: str
    extracted_fields: List[ExtractedFieldOut] = []

from __future__ import annotations

import uuid
from typing import List

from pydantic import BaseModel, ConfigDict

from app.schemas.document import DocumentOut
from app.schemas.extracted_field import ExtractedFieldOut
from app.schemas.rule_result import RuleResultOut


class AnalysisResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    process_id: uuid.UUID
    status_sugerido: str
    documentos_identificados: List[DocumentOut] = []
    campos_extraidos: List[ExtractedFieldOut] = []
    pendencias: List[RuleResultOut] = []
    alertas: List[RuleResultOut] = []
    inconsistencias: List[RuleResultOut] = []
    proxima_acao: str

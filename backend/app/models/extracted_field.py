from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Optional

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.document import Document


class ExtractedField(Base):
    __tablename__ = "extracted_fields"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, primary_key=True, default=uuid.uuid4
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, sa.ForeignKey("documents.id"), nullable=False
    )
    # field_name values: nome_completo, cpf, rg, data_nascimento,
    # estado_civil, endereco, data_emissao, orgao_emissor
    field_name: Mapped[str] = mapped_column(sa.String(100), nullable=False)
    field_value: Mapped[str] = mapped_column(sa.Text, nullable=False)
    confidence: Mapped[float] = mapped_column(sa.Float, default=0.0)
    source_fragment: Mapped[Optional[str]] = mapped_column(sa.Text, nullable=True)

    document: Mapped["Document"] = relationship(
        "Document", back_populates="extracted_fields"
    )

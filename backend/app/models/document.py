from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.process import Process
    from app.models.extracted_field import ExtractedField


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, primary_key=True, default=uuid.uuid4
    )
    process_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, sa.ForeignKey("processes.id"), nullable=False
    )
    file_name: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(sa.String(500), nullable=False)
    mime_type: Mapped[str] = mapped_column(sa.String(100), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        sa.DateTime, default=datetime.utcnow
    )
    # detected_type values: rg, cpf, cnh, certidao_casamento,
    # comprovante_endereco, procuracao_anterior, outros
    detected_type: Mapped[Optional[str]] = mapped_column(
        sa.String(100), nullable=True
    )
    text_content: Mapped[Optional[str]] = mapped_column(sa.Text, nullable=True)
    # legibility_status values: pendente, legivel, baixa_legibilidade, ilegivel
    legibility_status: Mapped[str] = mapped_column(
        sa.String(50), default="pendente"
    )

    process: Mapped["Process"] = relationship("Process", back_populates="documents")
    extracted_fields: Mapped[List["ExtractedField"]] = relationship(
        "ExtractedField", back_populates="document", cascade="all, delete-orphan"
    )

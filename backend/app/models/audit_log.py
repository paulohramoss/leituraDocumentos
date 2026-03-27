from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any, Optional

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.process import Process


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, primary_key=True, default=uuid.uuid4
    )
    process_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, sa.ForeignKey("processes.id"), nullable=False
    )
    # action values: processo_criado, documento_enviado, documento_classificado,
    # dados_extraidos, regras_executadas, revisao_manual, status_alterado
    action: Mapped[str] = mapped_column(sa.String(200), nullable=False)
    details: Mapped[Optional[Any]] = mapped_column(sa.JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime, default=datetime.utcnow
    )

    process: Mapped["Process"] = relationship("Process", back_populates="audit_logs")

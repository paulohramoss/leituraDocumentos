from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.document import Document
    from app.models.rule_result import RuleResult
    from app.models.audit_log import AuditLog
    from app.models.manual_review import ManualReview


class Process(Base):
    __tablename__ = "processes"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, primary_key=True, default=uuid.uuid4
    )
    protocol_number: Mapped[str] = mapped_column(
        sa.String(50), unique=True, nullable=False
    )
    applicant_name: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    act_type: Mapped[str] = mapped_column(sa.String(100), default="Procuração")
    status: Mapped[str] = mapped_column(sa.String(50), default="rascunho")
    # status values: rascunho, em_analise, revisao_necessaria, pronto_conferencia, concluido
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        sa.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    notes: Mapped[Optional[str]] = mapped_column(sa.Text, nullable=True)

    documents: Mapped[List["Document"]] = relationship(
        "Document", back_populates="process", cascade="all, delete-orphan"
    )
    rule_results: Mapped[List["RuleResult"]] = relationship(
        "RuleResult", back_populates="process", cascade="all, delete-orphan"
    )
    audit_logs: Mapped[List["AuditLog"]] = relationship(
        "AuditLog", back_populates="process", cascade="all, delete-orphan"
    )
    manual_reviews: Mapped[List["ManualReview"]] = relationship(
        "ManualReview", back_populates="process", cascade="all, delete-orphan"
    )

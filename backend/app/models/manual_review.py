from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.process import Process


class ManualReview(Base):
    __tablename__ = "manual_reviews"

    id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, primary_key=True, default=uuid.uuid4
    )
    process_id: Mapped[uuid.UUID] = mapped_column(
        sa.Uuid, sa.ForeignKey("processes.id"), nullable=False
    )
    reviewer_name: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(sa.Text, nullable=True)
    reviewed_at: Mapped[datetime] = mapped_column(
        sa.DateTime, default=datetime.utcnow
    )
    final_status: Mapped[str] = mapped_column(sa.String(50), nullable=False)

    process: Mapped["Process"] = relationship(
        "Process", back_populates="manual_reviews"
    )

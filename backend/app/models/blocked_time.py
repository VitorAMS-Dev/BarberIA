from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class BlockedTime(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "blocked_times"
    __table_args__ = (
        ForeignKeyConstraint(
            ["professional_id", "tenant_id"],
            ["professionals.id", "professionals.tenant_id"],
            ondelete="CASCADE",
        ),
        CheckConstraint("end_at > start_at", name="ck_blocked_times_valid_time_range"),
    )

    tenant_id: Mapped[UUID] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    professional_id: Mapped[UUID] = mapped_column(nullable=False)
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)

    tenant: Mapped["Tenant"] = relationship(back_populates="blocked_times")
    professional: Mapped["Professional"] = relationship(
        back_populates="blocked_times",
        foreign_keys=[professional_id],
    )

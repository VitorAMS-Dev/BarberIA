from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class Professional(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "professionals"
    __table_args__ = (UniqueConstraint("id", "tenant_id", name="uq_professionals_id_tenant"),)

    tenant_id: Mapped[UUID] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(32))
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    tenant: Mapped["Tenant"] = relationship(back_populates="professionals")
    appointments: Mapped[list["Appointment"]] = relationship(
        back_populates="professional",
        foreign_keys="Appointment.professional_id",
    )
    business_hours: Mapped[list["BusinessHour"]] = relationship(
        back_populates="professional",
        foreign_keys="BusinessHour.professional_id",
    )
    blocked_times: Mapped[list["BlockedTime"]] = relationship(
        back_populates="professional",
        foreign_keys="BlockedTime.professional_id",
    )

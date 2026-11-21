from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class Tenant(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "tenants"

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(32))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    users: Mapped[list["User"]] = relationship(back_populates="tenant")
    customers: Mapped[list["Customer"]] = relationship(back_populates="tenant")
    professionals: Mapped[list["Professional"]] = relationship(back_populates="tenant")
    services: Mapped[list["Service"]] = relationship(back_populates="tenant")
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="tenant")
    business_hours: Mapped[list["BusinessHour"]] = relationship(back_populates="tenant")
    blocked_times: Mapped[list["BlockedTime"]] = relationship(back_populates="tenant")

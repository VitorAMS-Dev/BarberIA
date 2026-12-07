from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """Todas as consultas exigem tenant_id: não existe método sem escopo de tenant."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, tenant_id: UUID, user_id: UUID) -> User | None:
        return self.db.scalar(select(User).where(User.tenant_id == tenant_id, User.id == user_id))

    def get_by_email(self, tenant_id: UUID, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.tenant_id == tenant_id, User.email == email))

    def list_by_tenant(self, tenant_id: UUID) -> list[User]:
        return list(self.db.scalars(select(User).where(User.tenant_id == tenant_id).order_by(User.created_at)))

    def add(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        return user

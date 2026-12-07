from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import AuthenticationError
from app.core.security import (
    DUMMY_PASSWORD_HASH,
    InvalidTokenError,
    create_access_token,
    decode_access_token,
    verify_password,
)
from app.models.user import User
from app.repositories.tenant import TenantRepository
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, TokenResponse

INVALID_CREDENTIALS = "Credenciais inválidas"


class AuthService:
    def __init__(self, db: Session) -> None:
        self.tenants = TenantRepository(db)
        self.users = UserRepository(db)

    def login(self, data: LoginRequest) -> TokenResponse:
        tenant = self.tenants.get_by_slug(data.tenant_slug)
        user = self.users.get_by_email(tenant.id, data.email) if tenant else None

        # Sempre executa uma verificação de hash, para não revelar por tempo se o usuário existe.
        password_ok = verify_password(data.password, user.password_hash if user else DUMMY_PASSWORD_HASH)

        if not (tenant and user and password_ok and tenant.is_active and user.is_active):
            raise AuthenticationError(INVALID_CREDENTIALS)

        settings = get_settings()
        return TokenResponse(
            access_token=create_access_token(user.id, tenant.id),
            expires_in=settings.access_token_expire_minutes * 60,
        )

    def user_from_token(self, token: str) -> User:
        try:
            user_id, tenant_id = decode_access_token(token)
        except InvalidTokenError as exc:
            raise AuthenticationError("Token inválido ou expirado") from exc

        tenant = self.tenants.get_by_id(tenant_id)
        user = self.users.get_by_id(tenant_id, user_id)
        if not (tenant and user and tenant.is_active and user.is_active):
            raise AuthenticationError("Token inválido ou expirado")
        return user

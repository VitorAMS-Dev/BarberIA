from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.repositories.user import UserRepository
from app.schemas.user import UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserResponse])
def list_users(current_user: CurrentUser, db: DbSession) -> list[UserResponse]:
    """Lista os usuários do tenant do usuário autenticado; o tenant vem do token, nunca do cliente."""
    users = UserRepository(db).list_by_tenant(current_user.tenant_id)
    return [UserResponse.model_validate(user) for user in users]

from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.repositories.tenant import TenantRepository
from app.schemas.tenant import TenantResponse

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.get("", response_model=list[TenantResponse])
def list_tenants(current_user: CurrentUser, db: DbSession) -> list[TenantResponse]:
    """Retorna apenas o estabelecimento do usuário autenticado (nunca os demais tenants)."""
    tenant = TenantRepository(db).get_by_id(current_user.tenant_id)
    return [TenantResponse.model_validate(tenant)] if tenant else []

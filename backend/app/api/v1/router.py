from fastapi import APIRouter

from app.api.v1.endpoints import auth, tenants, users
from app.core.config import get_settings

api_router = APIRouter(prefix="/api/v1")


@api_router.get("/", tags=["root"])
def api_root() -> dict[str, str]:
    settings = get_settings()
    return {"name": settings.app_name, "version": settings.app_version, "api": "v1"}


api_router.include_router(auth.router)
api_router.include_router(tenants.router)
api_router.include_router(users.router)

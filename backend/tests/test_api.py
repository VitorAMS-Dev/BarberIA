import pytest
from sqlalchemy.exc import OperationalError

from app.core.security import create_access_token, hash_password, verify_password
from app.database.session import get_db
from app.main import app
from app.models.tenant import Tenant
from app.models.user import User, UserRole

PASSWORD = "senha-segura-123"


def seed_tenant(client, slug: str, admin_email: str = "admin@example.com", *, tenant_active=True, user_active=True):
    with client.session_factory() as db:
        tenant = Tenant(name=f"Tenant {slug}", slug=slug, email=f"{slug}@example.com", is_active=tenant_active)
        db.add(tenant)
        db.flush()
        user = User(
            tenant_id=tenant.id,
            name=f"Admin {slug}",
            email=admin_email,
            password_hash=hash_password(PASSWORD),
            role=UserRole.owner,
            is_active=user_active,
        )
        db.add(user)
        db.commit()
        return tenant.id, user.id


def login(client, slug: str, email: str = "admin@example.com", password: str = PASSWORD):
    return client.post("/api/v1/auth/login", json={"tenant_slug": slug, "email": email, "password": password})


def auth_header(client, slug: str, email: str = "admin@example.com"):
    token = login(client, slug, email).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_checks_database(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_returns_503_when_database_is_down(client):
    class BrokenSession:
        def execute(self, *_args, **_kwargs):
            raise OperationalError("SELECT 1", {}, Exception("connection refused"))

        def close(self):
            pass

    def broken_get_db():
        yield BrokenSession()

    app.dependency_overrides[get_db] = broken_get_db
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["database"] == "unavailable"


def test_api_root(client):
    response = client.get("/api/v1/")
    assert response.status_code == 200
    assert response.json()["api"] == "v1"


def test_password_hash_is_not_plaintext():
    hashed = hash_password(PASSWORD)
    assert PASSWORD not in hashed
    assert verify_password(PASSWORD, hashed)
    assert not verify_password("outra-senha", hashed)
    assert not verify_password(PASSWORD, "isto-nao-e-um-hash")


def test_login_success_and_me(client):
    seed_tenant(client, "central")
    response = login(client, "central")
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "admin@example.com"
    assert "password" not in me.text and "password_hash" not in me.text


@pytest.mark.parametrize(
    "slug,email,password",
    [
        ("central", "admin@example.com", "senha-errada"),
        ("central", "naoexiste@example.com", PASSWORD),
        ("naoexiste", "admin@example.com", PASSWORD),
    ],
)
def test_login_failures_are_indistinguishable(client, slug, email, password):
    seed_tenant(client, "central")
    response = login(client, slug, email, password)
    assert response.status_code == 401
    assert response.json() == {"detail": "Credenciais inválidas"}


def test_login_rejects_inactive_user_and_inactive_tenant(client):
    seed_tenant(client, "user-off", user_active=False)
    seed_tenant(client, "tenant-off", tenant_active=False)
    assert login(client, "user-off").status_code == 401
    assert login(client, "tenant-off").status_code == 401


@pytest.mark.parametrize("path", ["/api/v1/users", "/api/v1/tenants", "/api/v1/auth/me"])
def test_protected_routes_require_token(client, path):
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"Authorization": "Bearer token-invalido"}).status_code == 401


def test_users_are_isolated_by_tenant(client):
    seed_tenant(client, "tenant-a", "a@example.com")
    seed_tenant(client, "tenant-b", "b@example.com")

    users_a = client.get("/api/v1/users", headers=auth_header(client, "tenant-a", "a@example.com")).json()
    users_b = client.get("/api/v1/users", headers=auth_header(client, "tenant-b", "b@example.com")).json()

    assert [u["email"] for u in users_a] == ["a@example.com"]
    assert [u["email"] for u in users_b] == ["b@example.com"]
    assert users_a[0]["tenant_id"] != users_b[0]["tenant_id"]


def test_tenants_endpoint_only_returns_own_tenant(client):
    seed_tenant(client, "tenant-a", "a@example.com")
    seed_tenant(client, "tenant-b", "b@example.com")
    tenants = client.get("/api/v1/tenants", headers=auth_header(client, "tenant-a", "a@example.com")).json()
    assert [t["slug"] for t in tenants] == ["tenant-a"]


def test_token_of_deactivated_user_is_rejected(client):
    _tenant_id, user_id = seed_tenant(client, "central")
    headers = auth_header(client, "central")
    assert client.get("/api/v1/users", headers=headers).status_code == 200

    with client.session_factory() as db:
        db.get(User, user_id).is_active = False
        db.commit()
    assert client.get("/api/v1/users", headers=headers).status_code == 401


def test_token_with_mismatched_tenant_is_rejected(client):
    _ta, user_a = seed_tenant(client, "tenant-a", "a@example.com")
    tenant_b, _ub = seed_tenant(client, "tenant-b", "b@example.com")
    forged = create_access_token(user_a, tenant_b)  # usuário do tenant A com tenant_id do B
    response = client.get("/api/v1/users", headers={"Authorization": f"Bearer {forged}"})
    assert response.status_code == 401

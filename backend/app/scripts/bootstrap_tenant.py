"""Cria um estabelecimento e seu usuário administrador inicial.

Uso (a senha vem de BOOTSTRAP_ADMIN_PASSWORD ou de um prompt, nunca de argumento de linha de comando):

    python -m app.scripts.bootstrap_tenant --name "Barbearia Central" --slug central \\
        --email contato@central.com --admin-name "Dono" --admin-email dono@central.com
"""
import argparse
import getpass
import os
import sys

from app.core.security import hash_password
from app.database.connection import SessionLocal
from app.models.tenant import Tenant
from app.models.user import User
from app.schemas.tenant import TenantCreate
from app.schemas.user import UserCreate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", required=True)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--email", required=True, help="E-mail do estabelecimento")
    parser.add_argument("--admin-name", required=True)
    parser.add_argument("--admin-email", required=True)
    args = parser.parse_args()

    password = os.environ.get("BOOTSTRAP_ADMIN_PASSWORD") or getpass.getpass("Senha do administrador: ")

    tenant_data = TenantCreate(name=args.name, slug=args.slug, email=args.email)
    with SessionLocal() as db:
        tenant = Tenant(**tenant_data.model_dump())
        db.add(tenant)
        db.flush()
        user_data = UserCreate(
            tenant_id=tenant.id,
            name=args.admin_name,
            email=args.admin_email,
            password=password,
            role="owner",
        )
        db.add(
            User(
                tenant_id=tenant.id,
                name=user_data.name,
                email=user_data.email,
                password_hash=hash_password(user_data.password),
                role=user_data.role,
            )
        )
        db.commit()
        print(f"Tenant '{tenant.slug}' criado (id={tenant.id}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""add explicit user roles and customer privacy fields

Revision ID: 20261227_1818
Revises: 20261120_1858
Create Date: 2026-12-27 18:18:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "20261227_1818"
down_revision: Union[str, Sequence[str], None] = "20261120_1858"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    invalid_phones = bind.execute(
        sa.text("SELECT count(*) FROM customers WHERE phone !~ '^[+][1-9][0-9]{1,14}$'")
    ).scalar_one()
    if invalid_phones:
        raise RuntimeError(
            f"Cannot migrate {invalid_phones} customer phone(s): convert them to E.164 before upgrading."
        )

    invalid_roles = bind.execute(
        sa.text("SELECT count(*) FROM users WHERE role NOT IN "
                "('owner', 'manager', 'professional', 'reception')")
    ).scalar_one()
    if invalid_roles:
        raise RuntimeError(
            f"Cannot migrate {invalid_roles} user role(s): map them to the supported user roles before upgrading."
        )

    duplicate_phones = bind.execute(
        sa.text(
            "SELECT count(*) FROM ("
            "SELECT tenant_id, phone FROM customers "
            "GROUP BY tenant_id, phone HAVING count(*) > 1"
            ") AS duplicates"
        )
    ).scalar_one()
    if duplicate_phones:
        raise RuntimeError(
            f"Cannot migrate {duplicate_phones} duplicate customer phone(s): resolve duplicates per tenant first."
        )

    user_role = postgresql.ENUM(
        "owner",
        "manager",
        "professional",
        "reception",
        name="user_role",
    )
    user_role.create(bind, checkfirst=True)
    op.alter_column(
        "users",
        "role",
        existing_type=sa.String(length=50),
        type_=user_role,
        existing_nullable=False,
        postgresql_using="role::user_role",
    )

    op.alter_column("customers", "phone", existing_type=sa.String(length=32), type_=sa.String(length=16))
    op.add_column(
        "customers",
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
    )
    op.add_column("customers", sa.Column("anonymized_at", sa.DateTime(timezone=True), nullable=True))
    op.create_unique_constraint("uq_customers_tenant_phone", "customers", ["tenant_id", "phone"])
    op.create_check_constraint(
        "ck_customers_phone_e164",
        "customers",
        "phone ~ '^[+][1-9][0-9]{1,14}$'",
    )


def downgrade() -> None:
    op.drop_constraint("ck_customers_phone_e164", "customers", type_="check")
    op.drop_constraint("uq_customers_tenant_phone", "customers", type_="unique")
    op.drop_column("customers", "anonymized_at")
    op.drop_column("customers", "is_active")
    op.alter_column("customers", "phone", existing_type=sa.String(length=16), type_=sa.String(length=32))

    op.alter_column(
        "users",
        "role",
        existing_type=postgresql.ENUM(
            "owner",
            "manager",
            "professional",
            "reception",
            name="user_role",
        ),
        type_=sa.String(length=50),
        existing_nullable=False,
        postgresql_using="role::text",
    )
    postgresql.ENUM(name="user_role").drop(op.get_bind(), checkfirst=True)

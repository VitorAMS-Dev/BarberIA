from datetime import datetime, time, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.appointment import Appointment, AppointmentStatus
from app.models.blocked_time import BlockedTime
from app.models.business_hour import BusinessHour
from app.models.customer import Customer
from app.models.professional import Professional
from app.models.service import Service
from app.models.tenant import Tenant
from app.models.user import User, UserRole
from app.schemas.appointment import AppointmentCreate
from app.schemas.customer import CustomerCreate
from app.schemas.service import ServiceCreate
from app.schemas.user import UserCreate


def create_tenant(db_session, slug: str) -> Tenant:
    tenant = Tenant(name=f"Tenant {slug}", slug=slug, email=f"{slug}@example.com")
    db_session.add(tenant)
    db_session.flush()
    return tenant


def test_tenant_and_related_entities_persist(db_session):
    tenant = create_tenant(db_session, "central")
    user = User(
        tenant_id=tenant.id,
        name="Admin",
        email="admin@example.com",
        password_hash="hashed",
        role=UserRole.owner,
    )
    customer = Customer(
        tenant_id=tenant.id,
        name="João",
        phone="+5511999999999",
        email="joao@example.com",
    )
    professional = Professional(
        tenant_id=tenant.id,
        name="Maria",
        email="maria@example.com",
    )
    service = Service(
        tenant_id=tenant.id,
        name="Corte",
        price=Decimal("45.00"),
        duration_minutes=30,
    )
    db_session.add_all([user, customer, professional, service])
    db_session.flush()

    assert user.tenant is tenant
    assert customer.tenant is tenant
    assert customer.is_active is True
    assert customer.anonymized_at is None
    assert professional.tenant is tenant
    assert service.tenant is tenant
    assert db_session.query(Tenant).count() == 1


def test_user_email_is_unique_per_tenant(db_session):
    tenant_a = create_tenant(db_session, "tenant-a")
    tenant_b = create_tenant(db_session, "tenant-b")
    db_session.add_all([
        User(
            tenant_id=tenant_a.id,
            name="A",
            email="same@example.com",
            password_hash="one",
            role=UserRole.owner,
        ),
        User(tenant_id=tenant_b.id, name="B", email="same@example.com", password_hash="two", role=UserRole.owner),
    ])
    db_session.flush()

    db_session.add(User(
        tenant_id=tenant_a.id,
        name="Duplicate",
        email="same@example.com",
        password_hash="three",
        role=UserRole.owner,
    ))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_customer_phone_is_unique_per_tenant(db_session):
    tenant_a = create_tenant(db_session, "tenant-a")
    tenant_b = create_tenant(db_session, "tenant-b")
    db_session.add_all([
        Customer(tenant_id=tenant_a.id, name="A", phone="+5511999999999"),
        Customer(tenant_id=tenant_b.id, name="B", phone="+5511999999999"),
    ])
    db_session.flush()

    db_session.add(Customer(tenant_id=tenant_a.id, name="Duplicado", phone="+5511999999999"))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_appointment_cannot_cross_tenants(db_session):
    tenant_a = create_tenant(db_session, "tenant-a")
    tenant_b = create_tenant(db_session, "tenant-b")
    customer = Customer(tenant_id=tenant_a.id, name="Cliente A", phone="+5511999999999")
    professional = Professional(tenant_id=tenant_b.id, name="Profissional B")
    service = Service(tenant_id=tenant_b.id, name="Corte", price=Decimal("50.00"), duration_minutes=30)
    db_session.add_all([customer, professional, service])
    db_session.flush()

    now = datetime.now(timezone.utc)
    appointment = Appointment(
        tenant_id=tenant_a.id,
        customer_id=customer.id,
        professional_id=professional.id,
        service_id=service.id,
        start_at=now,
        end_at=now + timedelta(minutes=30),
    )
    db_session.add(appointment)
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_business_and_blocked_times(db_session):
    tenant = create_tenant(db_session, "horarios")
    professional = Professional(tenant_id=tenant.id, name="Joana")
    db_session.add(professional)
    db_session.flush()

    business_hour = BusinessHour(
        tenant_id=tenant.id,
        professional_id=professional.id,
        weekday=1,
        start_time=time(9),
        end_time=time(18),
    )
    now = datetime.now(timezone.utc)
    blocked = BlockedTime(
        tenant_id=tenant.id,
        professional_id=professional.id,
        start_at=now,
        end_at=now + timedelta(hours=1),
        reason="Almoço",
    )
    db_session.add_all([business_hour, blocked])
    db_session.flush()
    assert professional.business_hours == [business_hour]
    assert professional.blocked_times == [blocked]


def test_service_and_customer_schema_validation():
    customer = CustomerCreate(tenant_id="00000000-0000-0000-0000-000000000001", name="Ana", phone="+55 (11) 99999-9999")
    assert customer.phone == "+5511999999999"

    with pytest.raises(ValueError):
        CustomerCreate(tenant_id="00000000-0000-0000-0000-000000000001", name="Ana", phone="11999999999")

    with pytest.raises(ValueError):
        CustomerCreate(tenant_id="00000000-0000-0000-0000-000000000001", name="Ana", phone="+1234567890123456")

    service = ServiceCreate(
        tenant_id="00000000-0000-0000-0000-000000000001",
        name="Barba",
        price=Decimal("35.00"),
        duration_minutes=20,
    )
    assert service.price == Decimal("35.00")


def test_user_creation_requires_a_supported_role():
    with pytest.raises(ValueError):
        UserCreate(
            tenant_id="00000000-0000-0000-0000-000000000001",
            name="Ana",
            email="ana@example.com",
            password="senha-segura-123",
        )

    user = UserCreate(
        tenant_id="00000000-0000-0000-0000-000000000001",
        name="Ana",
        email="ana@example.com",
        password="senha-segura-123",
        role=UserRole.owner,
    )
    assert user.role is UserRole.owner


def test_appointment_schema_rejects_invalid_range():
    now = datetime.now(timezone.utc)
    with pytest.raises(ValueError):
        AppointmentCreate(
            tenant_id="00000000-0000-0000-0000-000000000001",
            customer_id="00000000-0000-0000-0000-000000000002",
            professional_id="00000000-0000-0000-0000-000000000003",
            service_id="00000000-0000-0000-0000-000000000004",
            start_at=now,
            end_at=now,
            status=AppointmentStatus.scheduled,
        )

import os
from contextlib import contextmanager
from uuid import uuid4

# Deve ser definido antes de importar a aplicação (Settings exige SECRET_KEY).
os.environ.setdefault("SECRET_KEY", "test-secret-key-with-at-least-32-chars!!")
os.environ.setdefault("ENVIRONMENT", "test")

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.database.base import Base
from app import models  # noqa: F401


@contextmanager
def isolated_test_database():
    from app.core.config import get_settings

    database_url = get_settings().database_url
    if not database_url.startswith("postgresql+psycopg://"):
        raise RuntimeError("Tests require PostgreSQL via DATABASE_URL")

    schema = f"test_{uuid4().hex}"
    admin_engine = create_engine(database_url)
    with admin_engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))

    engine = create_engine(
        database_url,
        connect_args={"options": f"-csearch_path={schema}"},
    )
    try:
        Base.metadata.create_all(engine)
        yield engine
    finally:
        engine.dispose()
        with admin_engine.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        admin_engine.dispose()


@pytest.fixture
def db_session():
    with isolated_test_database() as engine:
        session = sessionmaker(bind=engine, expire_on_commit=False)()
        try:
            yield session
        finally:
            session.close()


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    from app.database.session import get_db
    from app.main import app

    with isolated_test_database() as engine:
        testing_session = sessionmaker(bind=engine, expire_on_commit=False)

        def override_get_db():
            db = testing_session()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        test_client = TestClient(app)
        test_client.session_factory = testing_session
        try:
            yield test_client
        finally:
            app.dependency_overrides.clear()

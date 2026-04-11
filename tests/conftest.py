import os
from collections.abc import Generator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

os.environ["DATABASE_URL"] = "sqlite:///./test_pets.db"

from app import main
from app.database import Base, get_db


@pytest.fixture(scope="function", autouse=True)
def setup_database() -> Generator[None, None, None]:
    from app.database import engine

    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def test_session() -> Generator[Session, None, None]:
    from app.database import SessionLocal

    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture(scope="function")
def client(test_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield test_session

    main.app.dependency_overrides[get_db] = override_get_db

    with TestClient(main.app, raise_server_exceptions=False) as test_client:
        yield test_client

    main.app.dependency_overrides.clear()


@pytest.fixture
def sample_pet(test_session: Session) -> dict[str, Any]:
    from app.concepts.pet.models import PetDB, PetStatus
    from app.database import generate_id

    pet = PetDB(
        id=generate_id(),
        name="Fluffy",
        species="cat",
        status=PetStatus.AVAILABLE.value,
    )
    test_session.add(pet)
    test_session.commit()
    test_session.refresh(pet)
    return {
        "id": pet.id,
        "name": pet.name,
        "species": pet.species,
        "status": pet.status,
    }

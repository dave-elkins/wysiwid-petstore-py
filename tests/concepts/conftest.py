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
def sample_pet_data() -> dict[str, Any]:
    return {
        "name": "Fluffy",
        "species": "cat",
        "breed": "Persian",
        "age_years": 3.0,
    }


@pytest.fixture
def created_pet(test_session: Session, sample_pet_data):
    from app.concepts.pet.models import PetDB
    from app.database import generate_id

    pet = PetDB(
        id=generate_id(),
        name=sample_pet_data["name"],
        species=sample_pet_data["species"],
        breed=sample_pet_data["breed"],
        age_years=sample_pet_data["age_years"],
        status="available",
    )
    test_session.add(pet)
    test_session.commit()
    test_session.refresh(pet)
    return pet

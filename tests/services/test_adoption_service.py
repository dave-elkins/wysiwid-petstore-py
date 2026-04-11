from collections.abc import Generator

import pytest
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.concepts.pet.models import PetDB, PetStatus
from app.database import Base, generate_id
from app.services.adoption_service import AdoptionService


@pytest.fixture(scope="function")
def test_engine() -> Generator[Engine, None, None]:
    engine = create_engine(
        "sqlite:///:memory:", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def test_session(test_engine: Engine) -> Generator[Session, None, None]:
    session = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)()
    yield session


class TestAdoptionService:
    def test_process_adoption_success(
        self, test_session: Session, capsys: pytest.CaptureFixture[str]
    ) -> None:
        pet = PetDB(
            id=generate_id(),
            name="Fluffy",
            species="cat",
            status=PetStatus.AVAILABLE.value,
        )
        test_session.add(pet)
        test_session.commit()

        service = AdoptionService(db=test_session)
        adoption = service.process_adoption(
            pet_id=str(pet.id),
            adopter_name="John Doe",
            adopter_email="john@example.com",
        )

        assert adoption.pet_id == pet.id
        assert adoption.adopter_name == "John Doe"
        assert adoption.adopter_email == "john@example.com"

        test_session.refresh(pet)
        assert pet.status == PetStatus.UNAVAILABLE.value

        captured = capsys.readouterr()
        assert "Adoption confirmation sent to john@example.com" in captured.out
        assert "Fluffy" in captured.out

    def test_process_adoption_pet_not_found(self, test_session: Session) -> None:
        service = AdoptionService(db=test_session)
        with pytest.raises(ValueError, match="Pet nonexistent-id not found"):
            service.process_adoption(
                pet_id="nonexistent-id",
                adopter_name="John Doe",
                adopter_email="john@example.com",
            )

    def test_process_adoption_pet_unavailable(self, test_session: Session) -> None:
        pet = PetDB(
            id=generate_id(),
            name="Fluffy",
            species="cat",
            status=PetStatus.UNAVAILABLE.value,
        )
        test_session.add(pet)
        test_session.commit()

        service = AdoptionService(db=test_session)
        with pytest.raises(ValueError, match="is already adopted"):
            service.process_adoption(
                pet_id=str(pet.id),
                adopter_name="John Doe",
                adopter_email="john@example.com",
            )

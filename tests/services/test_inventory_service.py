from collections.abc import Generator

import pytest
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.concepts.pet.models import PetDB, PetStatus
from app.database import Base, generate_id
from app.services.inventory_service import InventoryService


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


class TestInventoryService:
    def test_mark_unavailable_success(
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

        service = InventoryService(db=test_session)
        service.mark_unavailable(pet_id=str(pet.id), reason="Medical issue")

        test_session.refresh(pet)
        assert pet.status == PetStatus.UNAVAILABLE.value

        captured = capsys.readouterr()
        assert "Waitlist notification for pet" in captured.out
        assert "Medical issue" in captured.out

    def test_mark_unavailable_pet_not_found(self, test_session: Session) -> None:
        service = InventoryService(db=test_session)
        service.mark_unavailable(pet_id="nonexistent-id", reason="Medical issue")

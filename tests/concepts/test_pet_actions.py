import asyncio

import pytest
from sqlalchemy.orm import Session

from app.concepts.pet import actions
from app.concepts.pet.actions import PetNotAvailableError, PetNotFoundError
from app.concepts.pet.models import PetIn, PetStatus


class TestAdd:
    def test_add_returns_action_record(self, test_session: Session) -> None:
        data = PetIn(name="Buddy", species="dog", breed="Labrador", age_years=2.0)
        record = actions.add(test_session, data)

        assert record.concept == "pet"
        assert record.action == "add"
        assert record.payload.id is not None
        assert record.payload.name == "Buddy"
        assert record.payload.species == "dog"


class TestRemove:
    def test_remove_success(self, test_session: Session, created_pet) -> None:
        record = actions.remove(test_session, created_pet.id)

        assert record.action == "remove"
        assert record.payload.id == created_pet.id

        with pytest.raises(PetNotFoundError):
            actions.get(test_session, created_pet.id)

    def test_remove_not_found(self, test_session: Session) -> None:
        with pytest.raises(PetNotFoundError):
            actions.remove(test_session, "nonexistent-id")


class TestMarkUnavailable:
    def test_mark_unavailable_success(self, test_session: Session, created_pet) -> None:
        record = asyncio.run(
            actions.mark_unavailable(test_session, created_pet.id, reason="adopted")
        )

        assert record.action == "mark_unavailable"
        assert record.payload.status == PetStatus.UNAVAILABLE

    def test_mark_unavailable_with_reason(
        self, test_session: Session, created_pet
    ) -> None:
        record = asyncio.run(
            actions.mark_unavailable(
                test_session, created_pet.id, reason="needs medical care"
            )
        )

        assert record.action == "mark_unavailable"

    def test_mark_unavailable_not_found(self, test_session: Session) -> None:
        with pytest.raises(PetNotFoundError):
            asyncio.run(
                actions.mark_unavailable(test_session, "nonexistent-id", reason="test")
            )

    def test_mark_unavailable_already_unavailable(
        self, test_session: Session, created_pet
    ) -> None:
        asyncio.run(actions.mark_unavailable(test_session, created_pet.id))

        with pytest.raises(PetNotAvailableError):
            asyncio.run(actions.mark_unavailable(test_session, created_pet.id))


class TestMarkAvailable:
    def test_mark_available_success(self, test_session: Session, created_pet) -> None:
        asyncio.run(actions.mark_unavailable(test_session, created_pet.id))

        record = asyncio.run(actions.mark_available(test_session, created_pet.id))

        assert record.action == "mark_available"
        assert record.payload.status == PetStatus.AVAILABLE

    def test_mark_available_not_found(self, test_session: Session) -> None:
        with pytest.raises(PetNotFoundError):
            asyncio.run(actions.mark_available(test_session, "nonexistent-id"))


class TestGet:
    def test_get_returns_pet_out(self, test_session: Session, created_pet) -> None:
        pet = actions.get(test_session, created_pet.id)

        assert pet.id == created_pet.id
        assert pet.name == created_pet.name

    def test_get_not_found(self, test_session: Session) -> None:
        with pytest.raises(PetNotFoundError):
            actions.get(test_session, "nonexistent-id")


class TestListAll:
    def test_list_all_returns_all(self, test_session: Session) -> None:
        actions.add(test_session, PetIn(name="Pet1", species="dog"))
        actions.add(test_session, PetIn(name="Pet2", species="cat"))

        pets = actions.list_all(test_session)

        assert len(pets) == 2

    def test_list_all_filters_by_status(self, test_session: Session) -> None:
        actions.add(test_session, PetIn(name="Pet1", species="dog"))
        pet2 = actions.add(test_session, PetIn(name="Pet2", species="cat"))

        asyncio.run(actions.mark_unavailable(test_session, pet2.payload.id))

        available = actions.list_all(test_session, status=PetStatus.AVAILABLE)

        assert len(available) == 1
        assert available[0].name == "Pet1"

    def test_list_all_empty(self, test_session: Session) -> None:
        pets = actions.list_all(test_session)

        assert pets == []

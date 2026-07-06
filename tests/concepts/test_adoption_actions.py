import os

os.environ["DATABASE_URL"] = "sqlite:///./test_pets.db"

import asyncio

import pytest
from sqlalchemy.orm import Session

from app.concepts.adoption import actions, store
from app.concepts.adoption.models import AdoptionIn
from app.concepts.pet import store as pet_store
from app.concepts.reservation import store as reservation_store


class TestProcess:
    def test_process_returns_action_record(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        reservation = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )
        data = AdoptionIn(
            reservation_id=reservation.id,
            adopter_name="John Doe",
            adopter_email="john@example.com",
        )

        record = asyncio.run(actions.process(test_session, data, pet_id=pet.id))

        assert record.concept == "adoption"
        assert record.action == "process"
        assert record.payload.id is not None
        assert record.payload.reservation_id == reservation.id
        assert record.payload.pet_id == pet.id
        assert record.payload.adopter_name == "John Doe"
        assert record.payload.adopter_email == "john@example.com"

    def test_process_creates_adoption(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Max", species="cat", breed=None, age_years=None
        )
        reservation = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="Jane Doe",
            customer_email="jane@example.com",
        )
        data = AdoptionIn(
            reservation_id=reservation.id,
            adopter_name="Jane Doe",
            adopter_email="jane@example.com",
        )

        record = asyncio.run(actions.process(test_session, data, pet_id=pet.id))

        stored = store.get_adoption(test_session, record.payload.id)
        assert stored is not None
        assert stored.reservation_id == reservation.id
        assert stored.pet_id == pet.id
        assert stored.adopter_name == "Jane Doe"

    def test_process_rejects_duplicate_adoption(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Fluffy", species="dog", breed=None, age_years=None
        )
        reservation = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="First Owner",
            customer_email="first@example.com",
        )
        data = AdoptionIn(
            reservation_id=reservation.id,
            adopter_name="First Owner",
            adopter_email="first@example.com",
        )

        asyncio.run(actions.process(test_session, data, pet_id=pet.id))

        duplicate_data = AdoptionIn(
            reservation_id=reservation.id,
            adopter_name="Second Owner",
            adopter_email="second@example.com",
        )
        with pytest.raises(actions.AdoptionAlreadyExistsError):
            asyncio.run(
                actions.process(test_session, duplicate_data, pet_id=pet.id)
            )

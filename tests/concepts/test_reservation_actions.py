import os

os.environ["DATABASE_URL"] = "sqlite:///./test_pets.db"

import asyncio
from datetime import timedelta, timezone

import pytest
from sqlalchemy.orm import Session
from datetime import datetime

from app.concepts.pet import store as pet_store
from app.concepts.reservation import actions, store as reservation_store
from app.concepts.reservation.models import ReservationIn, ReservationStatus


class TestCreate:
    def test_create_returns_action_record(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        data = ReservationIn(
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        record = asyncio.run(actions.create(test_session, data))

        assert record.concept == "reservation"
        assert record.action == "create"
        assert record.payload.id is not None
        assert record.payload.pet_id == pet.id
        assert record.payload.customer_name == "John Doe"
        assert record.payload.customer_email == "john@example.com"

    def test_create_raises_on_duplicate_pet(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        data = ReservationIn(
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        asyncio.run(actions.create(test_session, data))

        with pytest.raises(actions.PetAlreadyReservedError):
            asyncio.run(actions.create(test_session, data))


class TestConvertToAdoption:
    def test_marks_reservation_as_converted(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        created = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        record = asyncio.run(actions.convert_to_adoption(test_session, created.id))

        assert record.concept == "reservation"
        assert record.action == "convert_to_adoption"
        assert record.payload.status == ReservationStatus.CONVERTED

    def test_raises_on_missing_reservation(self, test_session: Session) -> None:
        with pytest.raises(actions.ReservationNotFoundError):
            asyncio.run(actions.convert_to_adoption(test_session, "nonexistent"))

    def test_raises_on_non_active_reservation(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        created = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )
        reservation_store.set_status(
            test_session, created.id, ReservationStatus.CANCELLED
        )

        with pytest.raises(actions.ReservationNotActiveError):
            asyncio.run(actions.convert_to_adoption(test_session, created.id))


class TestCancel:
    def test_marks_reservation_as_cancelled(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        created = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        record = asyncio.run(actions.cancel(test_session, created.id))

        assert record.concept == "reservation"
        assert record.action == "cancel"
        assert record.payload.status == ReservationStatus.CANCELLED

    def test_raises_on_missing_reservation(self, test_session: Session) -> None:
        with pytest.raises(actions.ReservationNotFoundError):
            asyncio.run(actions.cancel(test_session, "nonexistent"))

    def test_raises_on_already_cancelled(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        created = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )
        reservation_store.set_status(
            test_session, created.id, ReservationStatus.CANCELLED
        )

        with pytest.raises(actions.ReservationNotActiveError):
            asyncio.run(actions.cancel(test_session, created.id))


class TestExpire:
    def test_expires_reservation(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        created = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )
        # Manually set expires_at in the past so the expiry check passes
        past_time = datetime.now(timezone.utc) - timedelta(hours=1)
        created.expires_at = past_time
        test_session.commit()

        record = asyncio.run(actions.expire(test_session, created.id))

        assert record.concept == "reservation"
        assert record.action == "expire"
        assert record.payload.status == ReservationStatus.EXPIRED

    def test_raises_on_missing_reservation(self, test_session: Session) -> None:
        with pytest.raises(actions.ReservationNotFoundError):
            asyncio.run(actions.expire(test_session, "nonexistent"))

    def test_raises_when_not_yet_expired(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        created = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        with pytest.raises(actions.ReservationNotActiveError):
            asyncio.run(actions.expire(test_session, created.id))

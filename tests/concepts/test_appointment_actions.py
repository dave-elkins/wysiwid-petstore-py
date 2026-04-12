import asyncio
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.orm import Session

from app.concepts.appointments import actions, store
from app.concepts.appointments.models import AppointmentIn, AppointmentStatus
from app.concepts.pet import store as pet_store


class TestBook:
    def test_book_returns_action_record(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data = AppointmentIn(
            pet_id=pet.id,
            customer_email="customer@example.com",
            timeslot=future_time,
        )

        record = asyncio.run(actions.book(test_session, data))

        assert record.concept == "appointment"
        assert record.action == "book"
        assert record.payload.id is not None
        assert record.payload.pet_id == pet.id
        assert record.payload.customer_email == "customer@example.com"
        assert record.payload.status == AppointmentStatus.BOOKED

    def test_book_creates_appointment(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Max", species="cat", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data = AppointmentIn(
            pet_id=pet.id,
            customer_email="test@example.com",
            timeslot=future_time,
        )

        record = asyncio.run(actions.book(test_session, data))

        stored = store.get_appointment(test_session, record.payload.id)
        assert stored is not None
        assert stored.pet_id == pet.id
        assert stored.customer_email == "test@example.com"
        assert stored.status == AppointmentStatus.BOOKED.value

    def test_book_rejects_overlapping_appointment(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Fluffy", species="dog", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data1 = AppointmentIn(
            pet_id=pet.id,
            customer_email="first@example.com",
            timeslot=future_time,
        )
        asyncio.run(actions.book(test_session, data1))

        overlapping_time = future_time + timedelta(minutes=30)
        data2 = AppointmentIn(
            pet_id=pet.id,
            customer_email="second@example.com",
            timeslot=overlapping_time,
        )

        with pytest.raises(actions.SlotNotAvailableError):
            asyncio.run(actions.book(test_session, data2))

    def test_book_allows_non_overlapping_appointment(
        self, test_session: Session
    ) -> None:
        pet = pet_store.create_pet(
            test_session, name="Rex", species="dog", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data1 = AppointmentIn(
            pet_id=pet.id,
            customer_email="first@example.com",
            timeslot=future_time,
        )
        asyncio.run(actions.book(test_session, data1))

        later_time = future_time + timedelta(hours=2)
        data2 = AppointmentIn(
            pet_id=pet.id,
            customer_email="second@example.com",
            timeslot=later_time,
        )

        record = asyncio.run(actions.book(test_session, data2))
        assert record.payload.id is not None


class TestCancel:
    def test_cancel_returns_action_record(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Spot", species="dog", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data = AppointmentIn(
            pet_id=pet.id,
            customer_email="cancel@example.com",
            timeslot=future_time,
        )
        booked = asyncio.run(actions.book(test_session, data))

        record = asyncio.run(actions.cancel(test_session, booked.payload.id))

        assert record.concept == "appointment"
        assert record.action == "cancel"
        assert record.payload.status == AppointmentStatus.CANCELLED

    def test_cancel_rejects_non_booked_appointment(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Mittens", species="cat", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data = AppointmentIn(
            pet_id=pet.id,
            customer_email="cancel@example.com",
            timeslot=future_time,
        )
        booked = asyncio.run(actions.book(test_session, data))
        asyncio.run(actions.cancel(test_session, booked.payload.id))

        with pytest.raises(actions.AppointmentNotBookedError):
            asyncio.run(actions.cancel(test_session, booked.payload.id))

    def test_cancel_raises_for_nonexistent_appointment(
        self, test_session: Session
    ) -> None:
        with pytest.raises(actions.AppointmentNotFoundError):
            asyncio.run(actions.cancel(test_session, "nonexistent-id"))


class TestMarkCompleted:
    def test_mark_completed_returns_action_record(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Bella", species="dog", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data = AppointmentIn(
            pet_id=pet.id,
            customer_email="complete@example.com",
            timeslot=future_time,
        )
        booked = asyncio.run(actions.book(test_session, data))

        record = asyncio.run(actions.mark_completed(test_session, booked.payload.id))

        assert record.concept == "appointment"
        assert record.action == "mark_completed"
        assert record.payload.status == AppointmentStatus.COMPLETED

    def test_mark_completed_rejects_non_booked_appointment(
        self, test_session: Session
    ) -> None:
        pet = pet_store.create_pet(
            test_session, name="Charlie", species="cat", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data = AppointmentIn(
            pet_id=pet.id,
            customer_email="complete@example.com",
            timeslot=future_time,
        )
        booked = asyncio.run(actions.book(test_session, data))
        asyncio.run(actions.cancel(test_session, booked.payload.id))

        with pytest.raises(actions.AppointmentNotBookedError):
            asyncio.run(actions.mark_completed(test_session, booked.payload.id))


class TestMarkMissed:
    def test_mark_missed_returns_action_record(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Daisy", species="dog", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data = AppointmentIn(
            pet_id=pet.id,
            customer_email="miss@example.com",
            timeslot=future_time,
        )
        booked = asyncio.run(actions.book(test_session, data))

        record = asyncio.run(actions.mark_missed(test_session, booked.payload.id))

        assert record.concept == "appointment"
        assert record.action == "mark_missed"
        assert record.payload.status == AppointmentStatus.MISSED

    def test_mark_missed_rejects_non_booked_appointment(
        self, test_session: Session
    ) -> None:
        pet = pet_store.create_pet(
            test_session, name="Shadow", species="cat", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        data = AppointmentIn(
            pet_id=pet.id,
            customer_email="miss@example.com",
            timeslot=future_time,
        )
        booked = asyncio.run(actions.book(test_session, data))
        asyncio.run(actions.mark_completed(test_session, booked.payload.id))

        with pytest.raises(actions.AppointmentNotBookedError):
            asyncio.run(actions.mark_missed(test_session, booked.payload.id))

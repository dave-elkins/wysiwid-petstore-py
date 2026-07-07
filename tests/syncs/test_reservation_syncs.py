import os

os.environ["DATABASE_URL"] = "sqlite:///./test_pets.db"

import asyncio
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

import app.syncs.reservation_syncs  # noqa: F401 — registers sync rules on engine
from app.concepts.appointments import store as appt_store
from app.concepts.appointments.models import AppointmentStatus
from app.concepts.pet import store as pet_store
from app.concepts.pet.models import PetStatus
from app.core import ActionRecord


@dataclass
class MockReservationPayload:
    id: str | None = None
    pet_id: str | None = None
    customer_email: str | None = None
    customer_name: str | None = None
    expires_at: datetime | None = None


class TestSyncHoldPetOnReservation:
    def test_holds_pet(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        record = ActionRecord(
            concept="reservation",
            action="create",
            payload=MockReservationPayload(pet_id=pet.id),
        )

        asyncio.run(
            app.syncs.reservation_syncs.sync_hold_pet_on_reservation(
                test_session, record
            )
        )

        updated_pet = pet_store.get_pet(test_session, pet.id)
        assert updated_pet is not None
        assert updated_pet.status == PetStatus.UNAVAILABLE.value


class TestSyncReleasePetOnReservationEnd:
    def test_releases_pet(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        pet_store.set_pet_status(test_session, pet.id, PetStatus.UNAVAILABLE)
        record = ActionRecord(
            concept="reservation",
            action="expire",
            payload=MockReservationPayload(pet_id=pet.id),
        )

        asyncio.run(
            app.syncs.reservation_syncs.sync_release_pet_on_reservation_end(
                test_session, record
            )
        )

        updated_pet = pet_store.get_pet(test_session, pet.id)
        assert updated_pet is not None
        assert updated_pet.status == PetStatus.AVAILABLE.value


class TestIntegration:
    def test_full_reservation_flow_via_engine(self, test_session: Session) -> None:
        from app.concepts.reservation import actions as reservation_actions
        from app.concepts.reservation.models import ReservationIn
        from app.engine import engine

        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        data = ReservationIn(
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        asyncio.run(
            engine.fire(
                test_session,
                "reservation",
                "create",
                reservation_actions.create,
                data=data,
            )
        )

        updated_pet = pet_store.get_pet(test_session, pet.id)
        assert updated_pet is not None
        assert updated_pet.status == PetStatus.UNAVAILABLE.value


class TestSyncCancelAppointmentsOnExpiry:
    def test_cancels_active_appointments_for_customer(
        self, test_session: Session
    ) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        appt1 = appt_store.create_appointment(
            test_session,
            pet_id=pet.id,
            customer_email="john@example.com",
            timeslot=future_time,
        )
        appt2 = appt_store.create_appointment(
            test_session,
            pet_id=pet.id,
            customer_email="john@example.com",
            timeslot=future_time + timedelta(hours=2),
        )

        record = ActionRecord(
            concept="reservation",
            action="expire",
            payload=MockReservationPayload(
                pet_id=pet.id, customer_email="john@example.com"
            ),
        )

        asyncio.run(
            app.syncs.reservation_syncs.sync_cancel_appointments_on_expiry(
                test_session, record
            )
        )

        updated_appt1 = appt_store.get_appointment(test_session, appt1.id)
        updated_appt2 = appt_store.get_appointment(test_session, appt2.id)
        assert updated_appt1 is not None
        assert updated_appt2 is not None
        assert updated_appt1.status == AppointmentStatus.CANCELLED.value
        assert updated_appt2.status == AppointmentStatus.CANCELLED.value

    def test_does_not_cancel_appointments_for_other_customers(
        self, test_session: Session
    ) -> None:
        pet = pet_store.create_pet(
            test_session, name="Max", species="cat", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        johns_appt = appt_store.create_appointment(
            test_session,
            pet_id=pet.id,
            customer_email="john@example.com",
            timeslot=future_time,
        )
        janes_appt = appt_store.create_appointment(
            test_session,
            pet_id=pet.id,
            customer_email="jane@example.com",
            timeslot=future_time + timedelta(hours=1),
        )

        record = ActionRecord(
            concept="reservation",
            action="expire",
            payload=MockReservationPayload(
                pet_id=pet.id, customer_email="john@example.com"
            ),
        )

        asyncio.run(
            app.syncs.reservation_syncs.sync_cancel_appointments_on_expiry(
                test_session, record
            )
        )

        updated_john = appt_store.get_appointment(test_session, johns_appt.id)
        updated_jane = appt_store.get_appointment(test_session, janes_appt.id)
        assert updated_john is not None
        assert updated_jane is not None
        assert updated_john.status == AppointmentStatus.CANCELLED.value
        assert updated_jane.status == AppointmentStatus.BOOKED.value


class TestCancelAppointmentsOnExpiryIntegration:
    def test_expiring_reservation_cancels_appointments(
        self, test_session: Session
    ) -> None:
        from app.concepts.reservation import actions as reservation_actions
        from app.concepts.reservation.models import ReservationIn, ReservationDB
        from app.concepts.reservation import store as reservation_store
        from app.engine import engine

        pet = pet_store.create_pet(
            test_session, name="Rex", species="dog", breed=None, age_years=None
        )
        future_time = datetime.now(UTC) + timedelta(days=1)

        appt = appt_store.create_appointment(
            test_session,
            pet_id=pet.id,
            customer_email="john@example.com",
            timeslot=future_time,
        )

        data = ReservationIn(
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )
        asyncio.run(
            engine.fire(
                test_session,
                "reservation",
                "create",
                reservation_actions.create,
                data=data,
            )
        )

        reservation = reservation_store.get_active_reservation_for_pet(
            test_session, pet.id
        )
        assert reservation is not None
        reservation_id = reservation.id

        reservation.expires_at = datetime.now(UTC) - timedelta(hours=1)
        test_session.commit()

        asyncio.run(
            engine.fire(
                test_session,
                "reservation",
                "expire",
                reservation_actions.expire,
                reservation_id=reservation_id,
            )
        )

        updated_appt = appt_store.get_appointment(test_session, appt.id)
        assert updated_appt is not None
        assert updated_appt.status == AppointmentStatus.CANCELLED.value

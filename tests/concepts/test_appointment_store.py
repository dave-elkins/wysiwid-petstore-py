from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.concepts.appointments import store
from app.concepts.appointments.models import AppointmentStatus


class TestCreateAppointment:
    def test_create_appointment_returns_appointment(
        self, test_session: Session
    ) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        appointment = store.create_appointment(
            test_session,
            pet_id="pet-123",
            customer_email="customer@example.com",
            timeslot=future_time,
        )

        assert appointment.id is not None
        assert appointment.pet_id == "pet-123"
        assert appointment.customer_email == "customer@example.com"
        assert appointment.timeslot.replace(tzinfo=None) == future_time.replace(
            tzinfo=None
        )
        assert appointment.status == AppointmentStatus.BOOKED.value


class TestGetAppointment:
    def test_get_appointment_returns_appointment(self, test_session: Session) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        created = store.create_appointment(
            test_session,
            pet_id="pet-456",
            customer_email="test@example.com",
            timeslot=future_time,
        )

        found = store.get_appointment(test_session, created.id)

        assert found is not None
        assert found.id == created.id
        assert found.pet_id == "pet-456"

    def test_get_appointment_returns_none_if_not_found(
        self, test_session: Session
    ) -> None:
        found = store.get_appointment(test_session, "nonexistent-id")
        assert found is None


class TestUpdateAppointmentStatus:
    def test_update_appointment_status_changes_status(
        self, test_session: Session
    ) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        created = store.create_appointment(
            test_session,
            pet_id="pet-789",
            customer_email="update@example.com",
            timeslot=future_time,
        )

        updated = store.update_appointment_status(
            test_session, created.id, AppointmentStatus.COMPLETED
        )

        assert updated is not None
        assert updated.status == AppointmentStatus.COMPLETED.value

    def test_update_appointment_returns_none_if_not_found(
        self, test_session: Session
    ) -> None:
        updated = store.update_appointment_status(
            test_session, "nonexistent-id", AppointmentStatus.CANCELLED
        )
        assert updated is None


class TestGetAppointmentsByPet:
    def test_get_appointments_by_pet_returns_appointments(
        self, test_session: Session
    ) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)
        pet_id = "pet-multi"

        store.create_appointment(
            test_session,
            pet_id=pet_id,
            customer_email="first@example.com",
            timeslot=future_time,
        )
        store.create_appointment(
            test_session,
            pet_id=pet_id,
            customer_email="second@example.com",
            timeslot=future_time + timedelta(hours=2),
        )

        appointments = store.get_appointments_by_pet(test_session, pet_id)

        assert len(appointments) == 2
        assert all(a.pet_id == pet_id for a in appointments)


class TestGetUpcoming:
    def test_get_upcoming_returns_future_booked(self, test_session: Session) -> None:
        future = datetime.now(UTC) + timedelta(days=1)
        past = datetime.now(UTC) - timedelta(days=1)

        future_appt = store.create_appointment(
            test_session,
            pet_id="pet-future",
            customer_email="future@example.com",
            timeslot=future,
        )
        store.create_appointment(
            test_session,
            pet_id="pet-past",
            customer_email="past@example.com",
            timeslot=past,
        )
        cancelled_future = store.create_appointment(
            test_session,
            pet_id="pet-cancelled",
            customer_email="cancelled@example.com",
            timeslot=future,
        )
        store.update_appointment_status(
            test_session, cancelled_future.id, AppointmentStatus.CANCELLED
        )

        upcoming = store.get_upcoming(test_session)

        upcoming_ids = [a.id for a in upcoming]
        assert future_appt.id in upcoming_ids
        assert cancelled_future.id not in upcoming_ids
        assert all(a.id == future_appt.id for a in upcoming)


class TestGetAppointmentsByStatus:
    def test_get_appointments_by_status_filters_correctly(
        self, test_session: Session
    ) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        booked_appt = store.create_appointment(
            test_session,
            pet_id="pet-booked",
            customer_email="booked@example.com",
            timeslot=future_time,
        )

        completed_appt = store.create_appointment(
            test_session,
            pet_id="pet-completed",
            customer_email="completed@example.com",
            timeslot=future_time + timedelta(hours=1),
        )
        store.update_appointment_status(
            test_session, completed_appt.id, AppointmentStatus.COMPLETED
        )

        booked_appointments = store.get_appointments_by_status(
            test_session, AppointmentStatus.BOOKED
        )
        completed_appointments = store.get_appointments_by_status(
            test_session, AppointmentStatus.COMPLETED
        )

        booked_ids = [a.id for a in booked_appointments]
        completed_ids = [a.id for a in completed_appointments]

        assert booked_appt.id in booked_ids
        assert completed_appt.id in completed_ids

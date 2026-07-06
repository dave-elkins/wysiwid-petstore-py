import os

os.environ["DATABASE_URL"] = "sqlite:///./test_pets.db"

from sqlalchemy.orm import Session

from app.concepts.pet import store as pet_store
from app.concepts.reservation import store as reservation_store
from app.concepts.reservation.models import ReservationStatus


class TestCreateReservation:
    def test_creates_reservation_with_active_status(
        self, test_session: Session
    ) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )

        reservation = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        assert reservation.id is not None
        assert reservation.pet_id == pet.id
        assert reservation.customer_name == "John Doe"
        assert reservation.customer_email == "john@example.com"
        assert reservation.status == ReservationStatus.ACTIVE.value
        assert reservation.created_at is not None
        assert reservation.expires_at is not None
        assert reservation.expires_at > reservation.created_at


class TestGetReservation:
    def test_returns_reservation_when_found(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        created = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        result = reservation_store.get_reservation(test_session, created.id)

        assert result is not None
        assert result.id == created.id

    def test_returns_none_when_not_found(self, test_session: Session) -> None:
        result = reservation_store.get_reservation(test_session, "nonexistent")
        assert result is None


class TestGetActiveReservationForPet:
    def test_returns_active_reservation(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        result = reservation_store.get_active_reservation_for_pet(
            test_session, pet.id
        )

        assert result is not None
        assert result.pet_id == pet.id

    def test_returns_none_when_no_active_reservation(
        self, test_session: Session
    ) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        result = reservation_store.get_active_reservation_for_pet(
            test_session, pet.id
        )
        assert result is None


class TestSetStatus:
    def test_updates_reservation_status(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        created = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        updated = reservation_store.set_status(
            test_session, created.id, ReservationStatus.CANCELLED
        )

        assert updated is not None
        assert updated.status == ReservationStatus.CANCELLED.value

    def test_returns_none_for_missing_reservation(
        self, test_session: Session
    ) -> None:
        result = reservation_store.set_status(
            test_session, "nonexistent", ReservationStatus.CANCELLED
        )
        assert result is None

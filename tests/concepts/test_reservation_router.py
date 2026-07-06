import os

os.environ["DATABASE_URL"] = "sqlite:///./test_pets.db"

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.concepts.pet import store as pet_store
from app.concepts.reservation import store as reservation_store
from app.concepts.reservation.models import ReservationStatus


class TestCreateReservationEndpoint:
    def test_create_reservation_returns_201(self, client: TestClient) -> None:
        response = client.post(
            "/pets/",
            json={"name": "Buddy", "species": "dog"},
        )
        pet_id = response.json()["id"]

        response = client.post(
            "/reservations/",
            json={
                "pet_id": pet_id,
                "customer_name": "John Doe",
                "customer_email": "john@example.com",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["pet_id"] == pet_id
        assert data["customer_name"] == "John Doe"
        assert data["status"] == "active"


class TestCancelReservationEndpoint:
    def test_cancel_reservation_returns_200(
        self, client: TestClient, test_session: Session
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

        response = client.post(f"/reservations/{reservation.id}/cancel")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "cancelled"


class TestConvertReservationEndpoint:
    def test_convert_reservation_returns_200(
        self, client: TestClient, test_session: Session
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

        response = client.post(f"/reservations/{reservation.id}/convert")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "converted"


class TestExpireReservationEndpoint:
    def test_expire_reservation_returns_200(
        self, client: TestClient, test_session: Session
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
        # Set expires_at in the past
        from datetime import timedelta, timezone, datetime

        reservation.expires_at = datetime.now(timezone.utc) - timedelta(hours=1)
        test_session.commit()

        response = client.post(f"/reservations/{reservation.id}/expire")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "expired"


class TestNotFound:
    def test_returns_404_for_nonexistent(self, client: TestClient) -> None:
        response = client.post("/reservations/nonexistent/cancel")
        assert response.status_code == 404

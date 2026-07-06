from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.concepts.pet import store as pet_store
from app.concepts.reservation import store as reservation_store


class TestProcessAdoption:
    def test_process_adoption_success(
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
        payload = {
            "reservation_id": reservation.id,
            "adopter_name": "John Doe",
            "adopter_email": "john@example.com",
        }
        response = client.post("/adoptions/", json=payload)

        assert response.status_code == 201, (
            f"Got {response.status_code}: {response.text}"
        )
        data = response.json()
        assert data["reservation_id"] == reservation.id
        assert data["pet_id"] == pet.id
        assert data["adopter_name"] == "John Doe"
        assert data["adopter_email"] == "john@example.com"
        assert "id" in data
        assert "adopted_at" in data

    def test_process_adoption_conflict(
        self, client: TestClient, test_session: Session
    ) -> None:
        pet = pet_store.create_pet(
            test_session, name="Fluffy", species="dog", breed=None, age_years=None
        )
        reservation = reservation_store.create_reservation(
            test_session,
            pet_id=pet.id,
            customer_name="First Owner",
            customer_email="first@example.com",
        )
        payload = {
            "reservation_id": reservation.id,
            "adopter_name": "First Owner",
            "adopter_email": "first@example.com",
        }
        response = client.post("/adoptions/", json=payload)
        assert response.status_code == 201, (
            f"Got {response.status_code}: {response.text}"
        )

        duplicate_payload = {
            "reservation_id": reservation.id,
            "adopter_name": "Second Owner",
            "adopter_email": "second@example.com",
        }
        response = client.post("/adoptions/", json=duplicate_payload)

        assert response.status_code == 409
        assert "already been converted" in response.json()["detail"]

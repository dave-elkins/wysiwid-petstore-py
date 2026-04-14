from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient


class TestBookAppointment:
    def test_book_appointment_success(self, client: TestClient, created_pet) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        payload = {
            "pet_id": created_pet.id,
            "customer_email": "customer@example.com",
            "timeslot": future_time.isoformat(),
        }
        response = client.post("/appointments/", json=payload)

        assert response.status_code == 201, (
            f"Got {response.status_code}: {response.text}"
        )
        data = response.json()
        assert data["pet_id"] == created_pet.id
        assert data["customer_email"] == "customer@example.com"
        assert data["status"] == "booked"
        assert "id" in data

    def test_book_appointment_pet_not_found(self, client: TestClient) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        payload = {
            "pet_id": "nonexistent-pet-id",
            "customer_email": "customer@example.com",
            "timeslot": future_time.isoformat(),
        }
        response = client.post("/appointments/", json=payload)

        assert response.status_code == 404
        assert "does not exist" in response.json()["detail"]

    def test_book_appointment_overlapping_slot(
        self, client: TestClient, created_pet
    ) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        payload1 = {
            "pet_id": created_pet.id,
            "customer_email": "first@example.com",
            "timeslot": future_time.isoformat(),
        }
        response1 = client.post("/appointments/", json=payload1)
        assert response1.status_code == 201

        overlapping_time = future_time + timedelta(minutes=30)
        payload2 = {
            "pet_id": created_pet.id,
            "customer_email": "second@example.com",
            "timeslot": overlapping_time.isoformat(),
        }
        response2 = client.post("/appointments/", json=payload2)

        assert response2.status_code == 409
        assert "already has an appointment" in response2.json()["detail"]


class TestCancelAppointment:
    def test_cancel_appointment_success(self, client: TestClient, created_pet) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        book_payload = {
            "pet_id": created_pet.id,
            "customer_email": "cancel@example.com",
            "timeslot": future_time.isoformat(),
        }
        book_response = client.post("/appointments/", json=book_payload)
        appointment_id = book_response.json()["id"]

        cancel_response = client.post(f"/appointments/{appointment_id}/cancel")

        assert cancel_response.status_code == 200
        assert cancel_response.json()["status"] == "cancelled"

    def test_cancel_nonexistent_appointment(self, client: TestClient) -> None:
        response = client.post("/appointments/nonexistent-id/cancel")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_cancel_non_booked_appointment(
        self, client: TestClient, created_pet
    ) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        book_payload = {
            "pet_id": created_pet.id,
            "customer_email": "cancel@example.com",
            "timeslot": future_time.isoformat(),
        }
        book_response = client.post("/appointments/", json=book_payload)
        appointment_id = book_response.json()["id"]

        client.post(f"/appointments/{appointment_id}/cancel")

        second_cancel_response = client.post(f"/appointments/{appointment_id}/cancel")

        assert second_cancel_response.status_code == 409
        assert "not in booked status" in second_cancel_response.json()["detail"]


class TestCompleteAppointment:
    def test_complete_appointment_success(
        self, client: TestClient, created_pet
    ) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        book_payload = {
            "pet_id": created_pet.id,
            "customer_email": "complete@example.com",
            "timeslot": future_time.isoformat(),
        }
        book_response = client.post("/appointments/", json=book_payload)
        appointment_id = book_response.json()["id"]

        complete_response = client.post(f"/appointments/{appointment_id}/complete")

        assert complete_response.status_code == 200
        assert complete_response.json()["status"] == "completed"

    def test_complete_nonexistent_appointment(self, client: TestClient) -> None:
        response = client.post("/appointments/nonexistent-id/complete")

        assert response.status_code == 404

    def test_complete_non_booked_appointment(
        self, client: TestClient, created_pet
    ) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        book_payload = {
            "pet_id": created_pet.id,
            "customer_email": "complete@example.com",
            "timeslot": future_time.isoformat(),
        }
        book_response = client.post("/appointments/", json=book_payload)
        appointment_id = book_response.json()["id"]

        client.post(f"/appointments/{appointment_id}/cancel")

        complete_response = client.post(f"/appointments/{appointment_id}/complete")

        assert complete_response.status_code == 409
        assert "not in booked status" in complete_response.json()["detail"]


class TestMissAppointment:
    def test_miss_appointment_success(self, client: TestClient, created_pet) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        book_payload = {
            "pet_id": created_pet.id,
            "customer_email": "miss@example.com",
            "timeslot": future_time.isoformat(),
        }
        book_response = client.post("/appointments/", json=book_payload)
        appointment_id = book_response.json()["id"]

        miss_response = client.post(f"/appointments/{appointment_id}/miss")

        assert miss_response.status_code == 200
        assert miss_response.json()["status"] == "missed"

    def test_miss_nonexistent_appointment(self, client: TestClient) -> None:
        response = client.post("/appointments/nonexistent-id/miss")

        assert response.status_code == 404

    def test_miss_non_booked_appointment(self, client: TestClient, created_pet) -> None:
        future_time = datetime.now(UTC) + timedelta(days=1)

        book_payload = {
            "pet_id": created_pet.id,
            "customer_email": "miss@example.com",
            "timeslot": future_time.isoformat(),
        }
        book_response = client.post("/appointments/", json=book_payload)
        appointment_id = book_response.json()["id"]

        client.post(f"/appointments/{appointment_id}/complete")

        miss_response = client.post(f"/appointments/{appointment_id}/miss")

        assert miss_response.status_code == 409
        assert "not in booked status" in miss_response.json()["detail"]

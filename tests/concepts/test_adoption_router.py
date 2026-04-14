from fastapi.testclient import TestClient


class TestProcessAdoption:
    def test_process_adoption_success(self, client: TestClient, created_pet) -> None:
        payload = {
            "pet_id": created_pet.id,
            "adopter_name": "John Doe",
            "adopter_email": "john@example.com",
        }
        response = client.post("/adoptions/", json=payload)

        assert response.status_code == 201, (
            f"Got {response.status_code}: {response.text}"
        )
        data = response.json()
        assert data["pet_id"] == created_pet.id
        assert data["adopter_name"] == "John Doe"
        assert data["adopter_email"] == "john@example.com"
        assert "id" in data
        assert "adopted_at" in data

    def test_process_adoption_conflict(self, client: TestClient, created_pet) -> None:
        payload = {
            "pet_id": created_pet.id,
            "adopter_name": "First Owner",
            "adopter_email": "first@example.com",
        }
        response = client.post("/adoptions/", json=payload)
        assert response.status_code == 201, (
            f"Got {response.status_code}: {response.text}"
        )

        duplicate_payload = {
            "pet_id": created_pet.id,
            "adopter_name": "Second Owner",
            "adopter_email": "second@example.com",
        }
        response = client.post("/adoptions/", json=duplicate_payload)

        assert response.status_code == 409
        assert "not available for adoption" in response.json()["detail"]

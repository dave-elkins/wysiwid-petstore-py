from fastapi.testclient import TestClient


class TestCreatePet:
    def test_create_pet_success(self, client: TestClient) -> None:
        payload = {
            "name": "Buddy",
            "species": "dog",
            "breed": "Labrador",
            "age_years": 2.0,
        }
        response = client.post("/pets/", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Buddy"
        assert data["species"] == "dog"
        assert data["status"] == "available"
        assert "id" in data

    def test_create_pet_minimal(self, client: TestClient) -> None:
        payload = {"name": "Max", "species": "dog"}
        response = client.post("/pets/", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Max"
        assert data["breed"] is None

    def test_create_pet_validation_error(self, client: TestClient) -> None:
        payload = {"species": "dog"}
        response = client.post("/pets/", json=payload)

        assert response.status_code == 422


class TestDeletePet:
    def test_delete_pet_success(self, client: TestClient, created_pet) -> None:
        response = client.delete(f"/pets/{created_pet.id}")

        assert response.status_code == 204

    def test_delete_pet_not_found(self, client: TestClient) -> None:
        response = client.delete("/pets/nonexistent-id")

        assert response.status_code == 404


class TestMarkUnavailable:
    def test_mark_unavailable_success(self, client: TestClient, created_pet) -> None:
        response = client.patch(
            f"/pets/{created_pet.id}/unavailable", json={"reason": "adopted"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "unavailable"

    def test_mark_unavailable_not_found(self, client: TestClient) -> None:
        response = client.patch(
            "/pets/nonexistent-id/unavailable", json={"reason": "test"}
        )

        assert response.status_code == 404

    def test_mark_unavailable_already_unavailable(
        self, client: TestClient, created_pet
    ) -> None:
        client.patch(f"/pets/{created_pet.id}/unavailable", json={"reason": "first"})

        response = client.patch(
            f"/pets/{created_pet.id}/unavailable", json={"reason": "second"}
        )

        assert response.status_code == 409


class TestMarkAvailable:
    def test_mark_available_success(self, client: TestClient, created_pet) -> None:
        client.patch(f"/pets/{created_pet.id}/unavailable", json={"reason": "temp"})

        response = client.patch(f"/pets/{created_pet.id}/available")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "available"

    def test_mark_available_not_found(self, client: TestClient) -> None:
        response = client.patch("/pets/nonexistent-id/available")

        assert response.status_code == 404


class TestGetPet:
    def test_get_pet_success(self, client: TestClient, created_pet) -> None:
        response = client.get(f"/pets/{created_pet.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == created_pet.id

    def test_get_pet_not_found(self, client: TestClient) -> None:
        response = client.get("/pets/nonexistent-id")

        assert response.status_code == 404


class TestListPets:
    def test_list_pets_empty(self, client: TestClient) -> None:
        response = client.get("/pets/")

        assert response.status_code == 200
        assert response.json() == []

    def test_list_pets_with_data(self, client: TestClient, created_pet) -> None:
        response = client.get("/pets/")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1

    def test_list_pets_filter_by_status(self, client: TestClient, created_pet) -> None:
        response = client.get("/pets/?status=available")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1

        response = client.get("/pets/?status=unavailable")

        assert response.status_code == 200
        assert response.json() == []

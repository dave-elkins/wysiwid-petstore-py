from fastapi.testclient import TestClient


class TestListPets:
    def test_list_pets_empty(self, client: TestClient) -> None:
        response = client.get("/pets/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_pets_with_data(
        self, client: TestClient, sample_pet: dict[str, str]
    ) -> None:
        response = client.get("/pets/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["id"] == sample_pet["id"]
        assert data[0]["name"] == "Fluffy"
        assert data[0]["species"] == "cat"


class TestGetPet:
    def test_get_pet_found(
        self, client: TestClient, sample_pet: dict[str, str]
    ) -> None:
        response = client.get(f"/pets/{sample_pet['id']}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_pet["id"]
        assert data["name"] == "Fluffy"

    def test_get_pet_not_found(self, client: TestClient) -> None:
        response = client.get("/pets/nonexistent-id")
        assert response.status_code == 404
        assert "Pet not found" in response.json()["detail"]


class TestCreatePet:
    def test_create_pet_success(self, client: TestClient) -> None:
        payload = {"name": "Buddy", "species": "dog"}
        response = client.post("/pets/", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Buddy"
        assert data["species"] == "dog"
        assert data["status"] == "available"
        assert "id" in data

    def test_create_pet_missing_name(self, client: TestClient) -> None:
        payload = {"species": "dog"}
        response = client.post("/pets/", json=payload)
        assert response.status_code == 422

    def test_create_pet_missing_species(self, client: TestClient) -> None:
        payload = {"name": "Buddy"}
        response = client.post("/pets/", json=payload)
        assert response.status_code == 422


class TestDeletePet:
    def test_delete_pet_success(
        self, client: TestClient, sample_pet: dict[str, str]
    ) -> None:
        response = client.delete(f"/pets/{sample_pet['id']}")
        assert response.status_code == 204

        get_response = client.get(f"/pets/{sample_pet['id']}")
        assert get_response.status_code == 404

    def test_delete_pet_not_found(self, client: TestClient) -> None:
        response = client.delete("/pets/nonexistent-id")
        assert response.status_code == 404

import pytest
from fastapi.testclient import TestClient


class TestListPets:
    def test_list_pets_empty(self, client: TestClient) -> None:
        response = client.get("/pets")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_pets_with_data(
        self, client: TestClient, sample_pet: dict[str, str]
    ) -> None:
        response = client.get("/pets")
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
        assert "Pet nonexistent-id not found" in response.json()["detail"]


class TestCreatePet:
    def test_create_pet_success(self, client: TestClient) -> None:
        payload = {"name": "Buddy", "species": "dog"}
        response = client.post("/pets", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Buddy"
        assert data["species"] == "dog"
        assert data["available"] is True
        assert "id" in data

    def test_create_pet_missing_name(self, client: TestClient) -> None:
        payload = {"species": "dog"}
        response = client.post("/pets", json=payload)
        assert response.status_code == 422

    def test_create_pet_missing_species(self, client: TestClient) -> None:
        payload = {"name": "Buddy"}
        response = client.post("/pets", json=payload)
        assert response.status_code == 422


class TestUpdatePet:
    def test_update_pet_all_fields(
        self, client: TestClient, sample_pet: dict[str, str]
    ) -> None:
        payload = {"name": "Max", "species": "dog", "available": False}
        response = client.put(f"/pets/{sample_pet['id']}", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Max"
        assert data["species"] == "dog"
        assert data["available"] is False

    def test_update_pet_partial(
        self, client: TestClient, sample_pet: dict[str, str]
    ) -> None:
        payload = {"name": "UpdatedName"}
        response = client.put(f"/pets/{sample_pet['id']}", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "UpdatedName"
        assert data["species"] == "cat"

    def test_update_pet_not_found(self, client: TestClient) -> None:
        payload = {"name": "Max"}
        response = client.put("/pets/nonexistent-id", json=payload)
        assert response.status_code == 404
        assert "Pet nonexistent-id not found" in response.json()["detail"]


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


class TestAdoptPet:
    def test_adopt_pet_success(
        self,
        client: TestClient,
        sample_pet: dict[str, str],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        payload = {"adopter_name": "John Doe", "adopter_email": "john@example.com"}
        response = client.post(f"/pets/{sample_pet['id']}/adopt", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["pet_id"] == sample_pet["id"]
        assert data["adopter_name"] == "John Doe"
        assert data["adopter_email"] == "john@example.com"

        get_response = client.get(f"/pets/{sample_pet['id']}")
        pet_data = get_response.json()
        assert pet_data["available"] is False

        captured = capsys.readouterr()
        assert "Adoption confirmation sent to john@example.com" in captured.out

    def test_adopt_pet_not_found(self, client: TestClient) -> None:
        payload = {"adopter_name": "John Doe", "adopter_email": "john@example.com"}
        response = client.post("/pets/nonexistent-id/adopt", json=payload)
        assert response.status_code == 500

    def test_adopt_pet_already_adopted(
        self, client: TestClient, sample_pet: dict[str, str]
    ) -> None:
        payload = {"adopter_name": "John Doe", "adopter_email": "john@example.com"}
        client.post(f"/pets/{sample_pet['id']}/adopt", json=payload)

        payload2 = {"adopter_name": "Jane Doe", "adopter_email": "jane@example.com"}
        response = client.post(f"/pets/{sample_pet['id']}/adopt", json=payload2)
        assert response.status_code == 500

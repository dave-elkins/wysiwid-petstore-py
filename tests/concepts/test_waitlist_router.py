from fastapi.testclient import TestClient


class TestJoinWaitlist:
    def test_join_waitlist_success(self, client: TestClient, sample_pet) -> None:
        payload = {
            "pet_id": sample_pet["id"],
            "customer_name": "Alice",
            "customer_email": "alice@example.com",
        }
        response = client.post("/waitlist/", json=payload)

        assert response.status_code == 201, (
            f"Got {response.status_code}: {response.text}"
        )
        data = response.json()
        assert data["pet_id"] == sample_pet["id"]
        assert data["customer_name"] == "Alice"
        assert data["customer_email"] == "alice@example.com"
        assert "id" in data
        assert "joined_at" in data

    def test_join_waitlist_multiple_for_same_pet(self, client: TestClient, sample_pet) -> None:
        payload1 = {
            "pet_id": sample_pet["id"],
            "customer_name": "Alice",
            "customer_email": "alice@example.com",
        }
        payload2 = {
            "pet_id": sample_pet["id"],
            "customer_name": "Bob",
            "customer_email": "bob@example.com",
        }

        r1 = client.post("/waitlist/", json=payload1)
        assert r1.status_code == 201

        r2 = client.post("/waitlist/", json=payload2)
        assert r2.status_code == 201

    def test_join_waitlist_missing_fields(self, client: TestClient) -> None:
        response = client.post("/waitlist/", json={"pet_id": "pet-1"})
        assert response.status_code == 422


class TestListWaitlist:
    def test_list_empty(self, client: TestClient) -> None:
        response = client.get("/waitlist/")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_returns_entries(self, client: TestClient, sample_pet) -> None:
        client.post(
            "/waitlist/",
            json={
                "pet_id": sample_pet["id"],
                "customer_name": "Alice",
                "customer_email": "a@x.com",
            },
        )
        client.post(
            "/waitlist/",
            json={
                "pet_id": sample_pet["id"],
                "customer_name": "Bob",
                "customer_email": "b@x.com",
            },
        )

        response = client.get("/waitlist/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

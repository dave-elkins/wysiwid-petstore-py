from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.concepts.adoption import store as adoption_store
from app.concepts.appointments import store as appointment_store
from app.concepts.pet import store as pet_store
from app.views.store_overview import actions as overview_actions
from app.views.store_overview import store as overview_store


class TestStoreOverviewModel:
    def test_overview_table_creation(self, test_session: Session) -> None:
        from app.views.store_overview.models import StoreOverviewDB

        overview = StoreOverviewDB(id="singleton")
        test_session.add(overview)
        test_session.commit()

        fetched = overview_store.get_overview(test_session)
        assert fetched is not None
        assert fetched.id == "singleton"
        assert fetched.available_pet_count == 0

    def test_upsert_creates_new(self, test_session: Session) -> None:
        overview = overview_store.upsert_overview(
            test_session, available_pet_count=5
        )
        assert overview.id == "singleton"
        assert overview.available_pet_count == 5

    def test_upsert_updates_existing(self, test_session: Session) -> None:
        overview_store.upsert_overview(test_session, available_pet_count=5)
        updated = overview_store.upsert_overview(test_session, available_pet_count=10)

        assert updated.available_pet_count == 10


class TestStoreOverviewActions:
    def test_get_returns_none_when_empty(self, test_session: Session) -> None:
        import asyncio

        result = asyncio.run(overview_actions.get(test_session))
        assert result is None

    def test_refresh_populates_overview(self, test_session: Session) -> None:
        import asyncio

        pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )

        result = asyncio.run(overview_actions.refresh(test_session))

        assert result.available_pet_count >= 1

    def test_get_returns_after_refresh(self, test_session: Session) -> None:
        import asyncio

        asyncio.run(overview_actions.refresh(test_session))
        result = asyncio.run(overview_actions.get(test_session))

        assert result is not None
        assert result.available_pet_count >= 0


class TestStoreOverviewRouter:
    def test_get_overview_returns_503_when_uninitialized(
        self, client: TestClient
    ) -> None:
        response = client.get("/views/store-overview")

        assert response.status_code == 503

    def test_get_overview_after_refresh(
        self, client: TestClient, test_session, sample_pet
    ) -> None:
        import asyncio

        asyncio.run(overview_actions.refresh(test_session))

        response = client.get("/views/store-overview")

        assert response.status_code == 200
        data = response.json()
        assert "available_pet_count" in data
        assert "upcoming_appointment_count" in data
        assert "recent_adoptions" in data
        assert "available_pets" in data

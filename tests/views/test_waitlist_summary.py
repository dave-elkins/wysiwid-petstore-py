import asyncio
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.concepts.waitlist import store as waitlist_store
from app.views import waitlist_summary


class TestWaitlistSummary:
    def test_empty_waitlist(self, test_session: Session) -> None:
        result = asyncio.run(waitlist_summary.get_summary(test_session))

        assert result.items == []
        assert result.total_pets_with_waitlist == 0

    def test_single_pet_waitlist(self, test_session: Session) -> None:
        waitlist_store.create_entry(
            test_session, pet_id="pet-1", customer_name="Alice", customer_email="a@x.com"
        )

        result = asyncio.run(waitlist_summary.get_summary(test_session))

        assert result.total_pets_with_waitlist == 1
        assert result.items[0].pet_id == "pet-1"
        assert result.items[0].customer_count == 1

    def test_multiple_pets_sorted_by_count(self, test_session: Session) -> None:
        waitlist_store.create_entry(
            test_session, pet_id="pet-1", customer_name="A", customer_email="a@x.com"
        )
        waitlist_store.create_entry(
            test_session, pet_id="pet-2", customer_name="B", customer_email="b@x.com"
        )
        waitlist_store.create_entry(
            test_session, pet_id="pet-2", customer_name="C", customer_email="c@x.com"
        )
        waitlist_store.create_entry(
            test_session, pet_id="pet-2", customer_name="D", customer_email="d@x.com"
        )

        result = asyncio.run(waitlist_summary.get_summary(test_session))

        assert result.total_pets_with_waitlist == 2
        assert result.items[0].pet_id == "pet-2"
        assert result.items[0].customer_count == 3
        assert result.items[1].pet_id == "pet-1"
        assert result.items[1].customer_count == 1

    def test_waitlist_summary_router(self, client, sample_pet) -> None:
        client.post(
            "/waitlist/",
            json={
                "pet_id": sample_pet["id"],
                "customer_name": "Alice",
                "customer_email": "a@x.com",
            },
        )
        response = client.get("/views/waitlist-summary")

        assert response.status_code == 200
        data = response.json()
        assert data["total_pets_with_waitlist"] == 1
        assert data["items"][0]["pet_id"] == sample_pet["id"]

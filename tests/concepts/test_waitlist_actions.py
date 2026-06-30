import asyncio

from sqlalchemy.orm import Session

from app.concepts.waitlist import actions, store
from app.concepts.waitlist.models import WaitlistIn


class TestJoin:
    def test_join_returns_action_record(self, test_session: Session) -> None:
        data = WaitlistIn(
            pet_id="pet-1",
            customer_name="Alice",
            customer_email="alice@example.com",
        )

        record = asyncio.run(actions.join(test_session, data))

        assert record.concept == "waitlist"
        assert record.action == "join"
        assert record.payload.id is not None
        assert record.payload.pet_id == "pet-1"
        assert record.payload.customer_name == "Alice"

    def test_join_persists_entry(self, test_session: Session) -> None:
        data = WaitlistIn(
            pet_id="pet-1",
            customer_name="Alice",
            customer_email="alice@example.com",
        )

        record = asyncio.run(actions.join(test_session, data))

        stored = store.get_all(test_session)
        assert len(stored) == 1
        assert stored[0].id == record.payload.id

import asyncio

from sqlalchemy.orm import Session

from app.concepts.notification import actions, store
from app.concepts.notification.models import NotificationIn


class TestSend:
    def test_send_returns_action_record(self, test_session: Session) -> None:
        data = NotificationIn(
            recipient_email="user@example.com",
            subject="Test Subject",
            body="Test body",
        )

        record = asyncio.run(actions.send(test_session, data))

        assert record.concept == "notification"
        assert record.action == "send"
        assert record.payload.id is not None
        assert record.payload.recipient_email == "user@example.com"
        assert record.payload.subject == "Test Subject"
        assert record.payload.body == "Test body"

    def test_send_persists_notification(self, test_session: Session) -> None:
        data = NotificationIn(
            recipient_email="persist@example.com",
            subject="Persist Subject",
            body="Persist body",
        )

        record = asyncio.run(actions.send(test_session, data))

        stored = store.get_notification(test_session, record.payload.id)
        assert stored is not None
        assert stored.recipient_email == "persist@example.com"
        assert stored.subject == "Persist Subject"

    def test_send_is_async(self, test_session: Session) -> None:
        data = NotificationIn(
            recipient_email="async@example.com",
            subject="Async Subject",
            body="Async body",
        )

        record = asyncio.run(actions.send(test_session, data))

        assert record.concept == "notification"

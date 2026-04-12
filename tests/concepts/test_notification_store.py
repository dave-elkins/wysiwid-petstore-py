from sqlalchemy.orm import Session

from app.concepts.notification import store


class TestCreateNotification:
    def test_create_notification_success(self, test_session: Session) -> None:
        notification = store.create_notification(
            test_session,
            recipient_email="user@example.com",
            subject="Test Subject",
            body="Test body content",
        )
        assert notification.id is not None
        assert notification.recipient_email == "user@example.com"
        assert notification.subject == "Test Subject"
        assert notification.body == "Test body content"
        assert notification.sent_at is not None

    def test_create_notification_multiple(self, test_session: Session) -> None:
        n1 = store.create_notification(
            test_session,
            recipient_email="user1@example.com",
            subject="Subject 1",
            body="Body 1",
        )
        n2 = store.create_notification(
            test_session,
            recipient_email="user2@example.com",
            subject="Subject 2",
            body="Body 2",
        )

        assert n1.id != n2.id
        assert n1.recipient_email != n2.recipient_email


class TestGetNotification:
    def test_get_notification_found(self, test_session: Session) -> None:
        notification = store.create_notification(
            test_session,
            recipient_email="found@example.com",
            subject="Found Subject",
            body="Found body",
        )

        result = store.get_notification(test_session, notification.id)
        assert result is not None
        assert result.id == notification.id
        assert result.recipient_email == "found@example.com"

    def test_get_notification_not_found(self, test_session: Session) -> None:
        result = store.get_notification(test_session, "nonexistent-id")
        assert result is None

import os

os.environ["DATABASE_URL"] = "sqlite:///./test_pets.db"

import asyncio
from dataclasses import dataclass

from sqlalchemy.orm import Session

import app.syncs.adoption_syncs
from app.concepts.notification import store as notification_store
from app.concepts.pet import actions as pet_actions
from app.concepts.pet import store as pet_store
from app.concepts.pet.models import PetStatus
from app.core import ActionRecord


@dataclass
class MockAdoptionPayload:
    pet_id: str | None = None
    adopter_email: str | None = None
    adopter_name: str | None = None


class TestSyncMarkPetUnavailable:
    def test_sync_marks_pet_unavailable(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )

        record = ActionRecord(
            concept="adoption",
            action="process",
            payload=MockAdoptionPayload(pet_id=pet.id),
        )

        asyncio.run(
            app.syncs.adoption_syncs.sync_mark_pet_unavailable(test_session, record)
        )

        updated_pet = pet_store.get_pet(test_session, pet.id)
        assert updated_pet is not None
        assert updated_pet.status == PetStatus.UNAVAILABLE.value


class TestSyncSendAdoptionConfirmation:
    def test_sync_creates_notification(self, test_session: Session) -> None:
        record = ActionRecord(
            concept="adoption",
            action="process",
            payload=MockAdoptionPayload(
                adopter_email="test@example.com",
                adopter_name="Test User",
            ),
        )

        asyncio.run(
            app.syncs.adoption_syncs.sync_send_adoption_confirmation(
                test_session, record
            )
        )

        notifications = notification_store.get_all_notifications(test_session)
        assert len(notifications) == 1
        assert notifications[0].recipient_email == "test@example.com"
        assert "Test User" in notifications[0].body


class TestAdoptionSyncsIntegration:
    def test_adoption_process_triggers_pet_unavailable(
        self, test_session: Session
    ) -> None:
        from app.concepts.adoption import actions as adoption_actions
        from app.concepts.adoption.models import AdoptionIn
        from app.engine import engine

        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )

        adoption_data = AdoptionIn(
            pet_id=pet.id,
            adopter_name="John Doe",
            adopter_email="john@example.com",
        )
        asyncio.run(
            engine.fire(
                test_session,
                "adoption",
                "process",
                adoption_actions.process,
                data=adoption_data,
            )
        )

        updated_pet = pet_actions.get(test_session, pet.id)
        assert updated_pet.status == PetStatus.UNAVAILABLE

    def test_adoption_process_sends_notification(self, test_session: Session) -> None:
        from app.concepts.adoption import actions as adoption_actions
        from app.concepts.adoption.models import AdoptionIn
        from app.engine import engine

        pet = pet_store.create_pet(
            test_session, name="Fluffy", species="cat", breed=None, age_years=None
        )

        adoption_data = AdoptionIn(
            pet_id=pet.id,
            adopter_name="Jane Doe",
            adopter_email="jane@example.com",
        )
        asyncio.run(
            engine.fire(
                test_session,
                "adoption",
                "process",
                adoption_actions.process,
                data=adoption_data,
            )
        )

        notifications = notification_store.get_all_notifications(test_session)
        assert len(notifications) >= 1

        notification = notifications[-1]
        assert notification.recipient_email == "jane@example.com"
        assert "Jane Doe" in notification.body

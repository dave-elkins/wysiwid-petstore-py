import os

os.environ["DATABASE_URL"] = "sqlite:///./test_pets.db"

import asyncio
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

import app.syncs.reservation_syncs  # noqa: F401 — registers sync rules on engine
from app.concepts.pet import store as pet_store
from app.concepts.pet.models import PetStatus
from app.core import ActionRecord


@dataclass
class MockReservationPayload:
    id: str | None = None
    pet_id: str | None = None
    customer_email: str | None = None
    customer_name: str | None = None
    expires_at: datetime | None = None


class TestSyncHoldPetOnReservation:
    def test_holds_pet(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        record = ActionRecord(
            concept="reservation",
            action="create",
            payload=MockReservationPayload(pet_id=pet.id),
        )

        asyncio.run(
            app.syncs.reservation_syncs.sync_hold_pet_on_reservation(
                test_session, record
            )
        )

        updated_pet = pet_store.get_pet(test_session, pet.id)
        assert updated_pet is not None
        assert updated_pet.status == PetStatus.UNAVAILABLE.value


class TestSyncReleasePetOnReservationEnd:
    def test_releases_pet(self, test_session: Session) -> None:
        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        pet_store.set_pet_status(test_session, pet.id, PetStatus.UNAVAILABLE)
        record = ActionRecord(
            concept="reservation",
            action="expire",
            payload=MockReservationPayload(pet_id=pet.id),
        )

        asyncio.run(
            app.syncs.reservation_syncs.sync_release_pet_on_reservation_end(
                test_session, record
            )
        )

        updated_pet = pet_store.get_pet(test_session, pet.id)
        assert updated_pet is not None
        assert updated_pet.status == PetStatus.AVAILABLE.value


class TestIntegration:
    def test_full_reservation_flow_via_engine(self, test_session: Session) -> None:
        from app.concepts.reservation import actions as reservation_actions
        from app.concepts.reservation.models import ReservationIn
        from app.engine import engine

        pet = pet_store.create_pet(
            test_session, name="Buddy", species="dog", breed=None, age_years=None
        )
        data = ReservationIn(
            pet_id=pet.id,
            customer_name="John Doe",
            customer_email="john@example.com",
        )

        asyncio.run(
            engine.fire(
                test_session,
                "reservation",
                "create",
                reservation_actions.create,
                data=data,
            )
        )

        updated_pet = pet_store.get_pet(test_session, pet.id)
        assert updated_pet is not None
        assert updated_pet.status == PetStatus.UNAVAILABLE.value

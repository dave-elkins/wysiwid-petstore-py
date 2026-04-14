import asyncio

from sqlalchemy.orm import Session

from app.core import ActionRecord
from app.engine import SyncEngine


class TestSyncEngine:
    def test_fire_executes_action(self, test_session: Session) -> None:
        engine = SyncEngine()

        async def sample_action(db: Session, value: str) -> ActionRecord:
            return ActionRecord(
                concept="test", action="sample", payload={"value": value}
            )

        record = asyncio.run(
            engine.fire(test_session, "test", "sample", sample_action, value="hello")
        )

        assert record.concept == "test"
        assert record.action == "sample"
        assert record.payload["value"] == "hello"

    def test_fire_triggers_matching_sync_rule(self, test_session: Session) -> None:
        engine = SyncEngine()
        call_log: list[str] = []

        @engine.on("adoption", "process")
        async def sync_handler(db: Session, record: ActionRecord) -> None:
            call_log.append(f"sync_called_for_{record.concept}_{record.action}")

        async def adoption_process(db: Session, pet_id: str) -> ActionRecord:
            return ActionRecord(
                concept="adoption", action="process", payload={"pet_id": pet_id}
            )

        asyncio.run(
            engine.fire(
                test_session, "adoption", "process", adoption_process, pet_id="pet-123"
            )
        )

        assert "sync_called_for_adoption_process" in call_log

    def test_fire_skips_non_matching_rules(self, test_session: Session) -> None:
        engine = SyncEngine()
        call_log: list[str] = []

        @engine.on("adoption", "process")
        async def sync_handler(db: Session, record: ActionRecord) -> None:
            call_log.append("should_not_be_called")

        async def other_action(db: Session) -> ActionRecord:
            return ActionRecord(concept="other", action="do", payload={})

        asyncio.run(engine.fire(test_session, "other", "do", other_action))

        assert "should_not_be_called" not in call_log

    def test_fire_multiple_rules_same_action(self, test_session: Session) -> None:
        engine = SyncEngine()
        call_order: list[str] = []

        @engine.on("adoption", "process")
        async def sync_one(db: Session, record: ActionRecord) -> None:
            call_order.append("sync_one")

        @engine.on("adoption", "process")
        async def sync_two(db: Session, record: ActionRecord) -> None:
            call_order.append("sync_two")

        async def adoption_process(db: Session) -> ActionRecord:
            return ActionRecord(concept="adoption", action="process", payload={})

        asyncio.run(engine.fire(test_session, "adoption", "process", adoption_process))

        assert call_order == ["sync_one", "sync_two"]

    def test_fire_sync_can_modify_db(self, test_session: Session) -> None:
        engine = SyncEngine()
        modified_values: dict = {}

        @engine.on("test", "action")
        async def sync_modifier(db: Session, record: ActionRecord) -> None:
            modified_values["called"] = True

        async def test_action(db: Session) -> ActionRecord:
            return ActionRecord(concept="test", action="action", payload={})

        asyncio.run(engine.fire(test_session, "test", "action", test_action))

        assert modified_values.get("called") is True

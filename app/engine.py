from collections.abc import Awaitable, Callable
from typing import Any

from sqlalchemy.orm import Session

from app.core import ActionRecord

SyncHandler = Callable[[Session, ActionRecord], Awaitable[ActionRecord | None]]
GuardHandler = Callable[[Session, dict[str, Any]], Awaitable[None]]


class SyncRule:
    def __init__(
        self,
        concept: str,
        action: str,
        handler: SyncHandler,
        compensate: SyncHandler | None = None,
    ) -> None:
        self.concept = concept
        self.action = action
        self.handler = handler
        self.compensate = compensate


class GuardRule:
    def __init__(self, concept: str, action: str, handler: GuardHandler) -> None:
        self.concept = concept
        self.action = action
        self.handler = handler


class SyncEngine:
    def __init__(self) -> None:
        self._rules: list[SyncRule] = []
        self._guards: list[GuardRule] = []

    def on(
        self, concept: str, action: str, compensate: SyncHandler | None = None
    ) -> Callable[[SyncHandler], SyncHandler]:
        """Register a sync rule — runs after action succeeds."""

        def decorator(handler: SyncHandler) -> SyncHandler:
            self._rules.append(SyncRule(concept, action, handler, compensate))
            return handler

        return decorator

    def guard(
        self, concept: str, action: str
    ) -> Callable[[GuardHandler], GuardHandler]:
        """Register a guard — runs before action, blocks it if it raises."""

        def decorator(handler: GuardHandler) -> GuardHandler:
            self._guards.append(GuardRule(concept, action, handler))
            return handler

        return decorator

    async def fire(
        self,
        db: Session,
        concept: str,
        action: str,
        action_fn: Callable[..., Awaitable[ActionRecord]],
        *args: Any,
        **kwargs: Any,
    ) -> ActionRecord:
        """
        Execute an action function, then trigger any sync rules
        registered for the resulting ActionRecord.
        """

        # Run guards first — any exception blocks the action
        for guard in self._guards:
            if guard.concept == concept and guard.action == action:
                await guard.handler(db, kwargs)

        # Execute the primary action
        record = await action_fn(db, *args, **kwargs)

        # Execute sync rules with compensation on failure
        executed: list[SyncRule] = []
        try:
            for rule in self._rules:
                if rule.concept == record.concept and rule.action == record.action:
                    await rule.handler(db, record)
                    executed.append(rule)
        except Exception as sync_error:
            # A sync rule failed — compensate in reverse order
            for completed_rule in reversed(executed):
                if completed_rule.compensate:
                    try:
                        await completed_rule.compensate(db, record)
                    except Exception as comp_error:
                        # Log but don't swallow — compensation itself failed
                        print(
                            f"Compensation failed for {completed_rule.handler.__name__}: {comp_error}"
                        )
            raise sync_error  # re-raise the original error

        return record


# The global engine instance — imported by syncs/ and routers
engine = SyncEngine()

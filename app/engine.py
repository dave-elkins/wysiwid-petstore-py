from collections.abc import Awaitable, Callable

from sqlalchemy.orm import Session

from app.core import ActionRecord

# Type alias for a sync rule handler
SyncHandler = Callable[[Session, ActionRecord], Awaitable[ActionRecord | None]]


class SyncRule:
    def __init__(self, concept: str, action: str, handler: SyncHandler):
        self.concept = concept
        self.action = action
        self.handler = handler


class SyncEngine:
    def __init__(self):
        self._rules: list[SyncRule] = []

    def on(self, concept: str, action: str):
        def decorator(handler: SyncHandler):
            self._rules.append(SyncRule(concept, action, handler))
            return handler

        return decorator

    async def fire(
        self, db: Session, action_fn: Callable, *args, **kwargs
    ) -> ActionRecord:
        """
        Execute an action function, then trigger any sync rules
        registered for the resulting ActionRecord.
        """
        # Execute the primary action
        record = await action_fn(db, *args, **kwargs)

        # Find and execute matching sync rules
        for rule in self._rules:
            if rule.concept == record.concept and rule.action == record.action:
                await rule.handler(db, record)

        return record


# The global engine instance — imported by syncs/ and routers
engine = SyncEngine()

from typing import Any

from pydantic import BaseModel


class ActionRecord(BaseModel):
    concept: str
    action: str
    payload: Any

    @classmethod
    def make(cls, concept: str, action: str, payload: Any) -> "ActionRecord":
        return cls(concept=concept, action=action, payload=payload)

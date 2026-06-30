from collections.abc import Sequence
from typing import Any

from pydantic import BaseModel
from sqlalchemy import JSON, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class StoreOverviewDB(Base):
    __tablename__ = "store_overview"

    id: Mapped[str] = mapped_column(String, primary_key=True, default="singleton")
    available_pet_count: Mapped[int] = mapped_column(Integer, default=0)
    upcoming_appointment_count: Mapped[int] = mapped_column(Integer, default=0)
    recent_adoptions: Mapped[Sequence[dict[str, Any]]] = mapped_column(
        JSON, default=list
    )
    available_pets: Mapped[Sequence[dict[str, Any]]] = mapped_column(
        JSON, default=list
    )


class StoreOverviewOut(BaseModel):
    available_pet_count: int
    upcoming_appointment_count: int
    recent_adoptions: list[dict[str, Any]]
    available_pets: list[dict[str, Any]]

    model_config = {"from_attributes": True}

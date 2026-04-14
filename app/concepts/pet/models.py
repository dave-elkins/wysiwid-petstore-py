from enum import StrEnum

from pydantic import BaseModel
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class PetStatus(StrEnum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"


# --- DB Model (private to store.py) ---


class PetDB(Base):
    __tablename__ = "pets"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    species: Mapped[str] = mapped_column(String, nullable=False)
    breed: Mapped[str] = mapped_column(String, nullable=True)
    age_years: Mapped[float] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String, default=PetStatus.AVAILABLE.value)


# --- Pydantic Models (public) ---


class PetIn(BaseModel):
    name: str
    species: str
    breed: str | None = None
    age_years: float | None = None


class PetOut(BaseModel):
    id: str
    name: str
    species: str
    breed: str | None
    age_years: float | None
    status: PetStatus

    model_config = {"from_attributes": True}


class PetStatusUpdate(BaseModel):
    reason: str | None = None

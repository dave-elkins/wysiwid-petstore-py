from datetime import datetime

from pydantic import BaseModel
from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AdoptionDB(Base):
    __tablename__ = "adoptions"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    reservation_id: Mapped[str] = mapped_column(String, nullable=False)
    pet_id: Mapped[str] = mapped_column(String, nullable=False)
    adopter_name: Mapped[str] = mapped_column(String, nullable=False)
    adopter_email: Mapped[str] = mapped_column(String, nullable=False)
    adopted_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class AdoptionIn(BaseModel):
    reservation_id: str
    adopter_name: str
    adopter_email: str


class AdoptionOut(BaseModel):
    id: str
    reservation_id: str
    pet_id: str
    adopter_name: str
    adopter_email: str
    adopted_at: datetime

    model_config = {"from_attributes": True}

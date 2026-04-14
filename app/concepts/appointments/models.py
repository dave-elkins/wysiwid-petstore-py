from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel
from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AppointmentStatus(StrEnum):
    BOOKED = "booked"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    MISSED = "missed"


class AppointmentDB(Base):
    __tablename__ = "appointments"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    pet_id: Mapped[str] = mapped_column(String, nullable=False)
    customer_email: Mapped[str] = mapped_column(String, nullable=False)
    timeslot: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String, default=AppointmentStatus.BOOKED.value)


class AppointmentIn(BaseModel):
    pet_id: str
    customer_email: str
    timeslot: datetime


class AppointmentOut(BaseModel):
    id: str
    pet_id: str
    customer_email: str
    timeslot: datetime
    status: AppointmentStatus

    model_config = {"from_attributes": True}

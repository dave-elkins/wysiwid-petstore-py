from typing import cast

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.concepts.appointments import actions
from app.concepts.appointments.models import AppointmentIn, AppointmentOut
from app.database import get_db
from app.engine import engine
from app.syncs.appointment_syncs import PetNotFoundError

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("/", response_model=AppointmentOut, status_code=201)
async def book_appointment(
    data: AppointmentIn, db: Session = Depends(get_db)
) -> AppointmentOut:
    try:
        record = await engine.fire(db, "appointment", "book", actions.book, data=data)
    except actions.SlotNotAvailableError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None
    except PetNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None

    return cast(AppointmentOut, record.payload)


@router.post("/{appointment_id}/cancel", response_model=AppointmentOut)
async def cancel_appointment(
    appointment_id: str, db: Session = Depends(get_db)
) -> AppointmentOut:
    try:
        record = await engine.fire(
            db, "appointment", "cancel", actions.cancel, appointment_id=appointment_id
        )
    except actions.AppointmentNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None
    except actions.AppointmentNotBookedError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None

    return cast(AppointmentOut, record.payload)


@router.post("/{appointment_id}/complete", response_model=AppointmentOut)
async def complete_appointment(
    appointment_id: str, db: Session = Depends(get_db)
) -> AppointmentOut:
    try:
        record = await engine.fire(
            db,
            "appointment",
            "mark_completed",
            actions.mark_completed,
            appointment_id=appointment_id,
        )
    except actions.AppointmentNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None
    except actions.AppointmentNotBookedError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None

    return cast(AppointmentOut, record.payload)


@router.post("/{appointment_id}/miss", response_model=AppointmentOut)
async def miss_appointment(
    appointment_id: str, db: Session = Depends(get_db)
) -> AppointmentOut:
    try:
        record = await engine.fire(
            db,
            "appointment",
            "mark_missed",
            actions.mark_missed,
            appointment_id=appointment_id,
        )
    except actions.AppointmentNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None
    except actions.AppointmentNotBookedError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None

    return cast(AppointmentOut, record.payload)

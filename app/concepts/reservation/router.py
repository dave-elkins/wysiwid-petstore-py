from typing import cast

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.engine import engine

from . import actions
from .models import ReservationIn, ReservationOut

router = APIRouter(prefix="/reservations", tags=["reservations"])


@router.post("/", response_model=ReservationOut, status_code=201)
async def create_reservation(
    data: ReservationIn, db: Session = Depends(get_db)
) -> ReservationOut:
    try:
        record = await engine.fire(
            db, "reservation", "create", actions.create, data=data
        )
    except actions.PetAlreadyReservedError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None

    return cast(ReservationOut, record.payload)


@router.post("/{reservation_id}/convert", response_model=ReservationOut)
async def convert_reservation(
    reservation_id: str, db: Session = Depends(get_db)
) -> ReservationOut:
    try:
        record = await engine.fire(
            db,
            "reservation",
            "convert_to_adoption",
            actions.convert_to_adoption,
            reservation_id=reservation_id,
        )
    except actions.ReservationNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None
    except actions.ReservationNotActiveError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None

    return cast(ReservationOut, record.payload)


@router.post("/{reservation_id}/expire", response_model=ReservationOut)
async def expire_reservation(
    reservation_id: str, db: Session = Depends(get_db)
) -> ReservationOut:
    try:
        record = await engine.fire(
            db,
            "reservation",
            "expire",
            actions.expire,
            reservation_id=reservation_id,
        )
    except actions.ReservationNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None
    except actions.ReservationNotActiveError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None

    return cast(ReservationOut, record.payload)


@router.post("/{reservation_id}/cancel", response_model=ReservationOut)
async def cancel_reservation(
    reservation_id: str, db: Session = Depends(get_db)
) -> ReservationOut:
    try:
        record = await engine.fire(
            db,
            "reservation",
            "cancel",
            actions.cancel,
            reservation_id=reservation_id,
        )
    except actions.ReservationNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None
    except actions.ReservationNotActiveError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None

    return cast(ReservationOut, record.payload)

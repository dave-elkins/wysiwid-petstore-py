from typing import cast

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db

from . import actions, store
from .models import WaitlistIn, WaitlistOut

router = APIRouter(prefix="/waitlist", tags=["waitlist"])


@router.post("/", response_model=WaitlistOut, status_code=201)
async def join_waitlist(
    data: WaitlistIn, db: Session = Depends(get_db)
) -> WaitlistOut:
    record = await actions.join(db, data)
    return cast(WaitlistOut, record.payload)


@router.get("/", response_model=list[WaitlistOut])
def list_waitlist(db: Session = Depends(get_db)) -> list[WaitlistOut]:
    entries = store.get_all(db)
    return [WaitlistOut.model_validate(e) for e in entries]

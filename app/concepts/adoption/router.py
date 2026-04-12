from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.engine import engine

from . import actions
from .models import AdoptionIn, AdoptionOut

router = APIRouter(prefix="/adoptions", tags=["adoptions"])


@router.post("/", response_model=AdoptionOut, status_code=201)
async def process_adoption(data: AdoptionIn, db: Session = Depends(get_db)):
    try:
        record = await engine.fire(db, actions.process, data)
        return record.payload
    except actions.AdoptionAlreadyExists:
        raise HTTPException(status_code=409, detail="This pet has already been adopted")

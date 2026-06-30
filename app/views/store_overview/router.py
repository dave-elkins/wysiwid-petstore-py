from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from . import actions
from .models import StoreOverviewOut

router = APIRouter(prefix="/views", tags=["views"])


@router.get("/store-overview", response_model=StoreOverviewOut)
async def get_store_overview(db: Session = Depends(get_db)) -> StoreOverviewOut:
    overview = await actions.get(db)
    if not overview:
        raise HTTPException(status_code=503, detail="Overview not yet initialized")
    return overview

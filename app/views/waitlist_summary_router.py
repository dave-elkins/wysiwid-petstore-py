from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db

from . import waitlist_summary

router = APIRouter(prefix="/views", tags=["views"])


@router.get(
    "/waitlist-summary", response_model=waitlist_summary.WaitlistSummaryOut
)
async def get_waitlist_summary(
    db: Session = Depends(get_db),
) -> waitlist_summary.WaitlistSummaryOut:
    return await waitlist_summary.get_summary(db)

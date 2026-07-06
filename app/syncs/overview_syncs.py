from sqlalchemy.orm import Session

from app.core import ActionRecord
from app.engine import engine
from app.views.store_overview import actions as overview_actions


@engine.on("pet", "add")
@engine.on("pet", "remove")
@engine.on("pet", "mark_unavailable")
@engine.on("pet", "mark_available")
async def sync_refresh_on_pet_change(db: Session, record: ActionRecord) -> None:
    await overview_actions.refresh(db)


@engine.on("adoption", "process")
async def sync_refresh_on_adoption(db: Session, record: ActionRecord) -> None:
    await overview_actions.refresh(db)


@engine.on("reservation", "create")
@engine.on("reservation", "expire")
@engine.on("reservation", "cancel")
@engine.on("reservation", "convert_to_adoption")
async def sync_refresh_on_reservation_change(db: Session, record: ActionRecord) -> None:
    await overview_actions.refresh(db)


@engine.on("appointment", "book")
@engine.on("appointment", "cancel")
@engine.on("appointment", "mark_completed")
async def sync_refresh_on_appointment_change(db: Session, record: ActionRecord) -> None:
    await overview_actions.refresh(db)

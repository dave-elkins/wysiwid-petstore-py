from collections import defaultdict

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.concepts.pet import store as pet_store
from app.concepts.waitlist import store as waitlist_store
from app.concepts.waitlist.models import WaitlistEntryDB


class WaitlistSummaryItem(BaseModel):
    pet_id: str
    pet_name: str | None
    customer_count: int
    most_recent_join: str


class WaitlistSummaryOut(BaseModel):
    items: list[WaitlistSummaryItem]
    total_pets_with_waitlist: int


async def get_summary(db: Session) -> WaitlistSummaryOut:
    all_entries = waitlist_store.get_all(db)

    grouped: dict[str, list[WaitlistEntryDB]] = defaultdict(list)
    for entry in all_entries:
        grouped[entry.pet_id].append(entry)

    items: list[WaitlistSummaryItem] = []
    for pet_id, entries in grouped.items():
        pet = pet_store.get_pet(db, pet_id)
        most_recent = max(entries, key=lambda e: e.joined_at)

        items.append(
            WaitlistSummaryItem(
                pet_id=pet_id,
                pet_name=pet.name if pet else None,
                customer_count=len(entries),
                most_recent_join=most_recent.joined_at.isoformat(),
            )
        )

    items.sort(key=lambda x: x.customer_count, reverse=True)

    return WaitlistSummaryOut(
        items=items,
        total_pets_with_waitlist=len(items),
    )

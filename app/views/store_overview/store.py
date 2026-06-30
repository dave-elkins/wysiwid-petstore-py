from typing import Any

from sqlalchemy.orm import Session

from .models import StoreOverviewDB


def get_overview(db: Session) -> StoreOverviewDB | None:
    return (
        db.query(StoreOverviewDB)
        .filter(StoreOverviewDB.id == "singleton")
        .first()
    )


def upsert_overview(db: Session, **fields: Any) -> StoreOverviewDB:
    overview = get_overview(db)
    if not overview:
        overview = StoreOverviewDB(id="singleton", **fields)
        db.add(overview)
    else:
        for key, value in fields.items():
            setattr(overview, key, value)
    db.commit()
    db.refresh(overview)
    return overview

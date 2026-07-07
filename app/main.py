from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.concepts.adoption.router import router as adoption_router
from app.concepts.appointments.router import router as appointment_router
from app.concepts.pet.router import router as pet_router
from app.concepts.reservation.router import router as reservation_router
from app.concepts.waitlist.router import router as waitlist_router
from app.database import init_db
from app.syncs import (
    adoption_syncs,  # noqa: F401 — registers adoption sync rules on engine
    overview_syncs,  # noqa: F401 — registers overview sync rules on engine
    reservation_syncs,  # noqa: F401 — registers reservation sync rules on engine
)
from app.views.store_overview.router import router as store_overview_router
from app.views.waitlist_summary_router import router as waitlist_summary_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    yield


app = FastAPI(
    title="Pet Store API",
    description="RESTful API for managing pets and processing adoptions",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(pet_router)
app.include_router(adoption_router)
app.include_router(appointment_router)
app.include_router(pet_router)
app.include_router(reservation_router)
app.include_router(waitlist_router)
app.include_router(waitlist_summary_router)
app.include_router(store_overview_router)


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")

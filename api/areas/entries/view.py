from fastapi import APIRouter, status

from areas.entries.repository import add_entry
from core.responses import CONFLICT
from db.connection import DatabaseDep
from db.tables import Entry

from .models import EntryCreate, EntryPublic

router = APIRouter()


# Return the SQLAlchemy model directly. `response_model` is how we tell
# fastapi what type it should actually be returning to the client.
#
# `response_model` must be a pydantic type.
#
# Routes should also be plain `def`, not `async def`, since our SQLAlchemy
# session is blocking.
@router.post(
    "",
    response_model=EntryPublic,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new entry.",
    responses=CONFLICT,
)
def create_entry(session: DatabaseDep, body: EntryCreate) -> Entry:
    entry = add_entry(session, name=body.name)
    session.commit()
    return entry

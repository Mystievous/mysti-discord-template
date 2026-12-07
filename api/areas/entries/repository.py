from sqlalchemy.orm import Session

from db.tables import Entry


# Adds the object, but the commit belongs to the view that calls it
def add_entry(session: Session, *, name: str) -> Entry:
    entry = Entry(name=name)
    session.add(entry)
    return entry

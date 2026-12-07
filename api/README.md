# FastAPI Application

This is the layer of the bot that deals with the database and other services directly.

# Database

The database table definitions are found in `./api/db/tables.py`.

These are SQLAlchemy table models.

Each one defines its table name, any constraints, and all columns present in that table.

Every constraint needs a name, so Alembic can find it again to change or drop it in a later migration. `BaseTable`'s `naming_convention` generates them (e.g. `entries_pk`, `entries_name_uq`), so don't pass `name=` yourself.

```py
class Entry(BaseTable):
    __tablename__ = "entries"
    __table_args__ = (
        PrimaryKeyConstraint("id"),
        UniqueConstraint("name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(45), nullable=False)
```

# Areas

Areas are how we categorize our routes. For example, if you have many routes pertaining to `users` (i.e. creating, updating, deleting, etc.), then those would go in a `areas/users` directory.

Each area contains 3 python files.

- `models.py`
  - This contains any needed pydantic definitions for the inputs and outputs of that area's endpoints.
- `view.py`
  - This is where the endpoints themselves are defined.
  - Endpoints that write to the database commit the session at the end, so a request's writes all succeed or fail together.
- `repository.py`
  - Plain functions that read from, or stage writes to, the database. They take the session as their first argument and never commit.

The `router` for each area's view is then included in `./api/core/router.py` like such:

```py
router.include_router(entry_router, prefix="/entries", tags=["entries"])
```

The tags allow us to easily organize them when viewing the generated docs, and when generating typescript code.

Every route included in this router (mounted under `/api`) requires a valid `api-key` header. Routes registered directly on `app` in `main.py` (e.g. `/healthcheck`) are public.

# Models

Models are defined as [pydantic](https://docs.pydantic.dev/latest/) models. This would be an example `models.py` file for reading and writing to/from the database.

```py
from typing import Annotated

from pydantic import BaseModel, Field

from core.types import OMITTED

# Types ##### ----->

# Matches the column, String(45)
EntryName = Annotated[str, Field(max_length=45)]


# Responses ##### ----->


class EntryPublic(BaseModel):
    id: int
    name: str


# Requests ##### ----->


class EntryCreate(BaseModel):
    name: EntryName


class EntryUpdate(BaseModel):
    name: EntryName = OMITTED
```

- `*Public` is the one that is exposed as the endpoint responses. It has no constraints, so a row that breaks a newer rule can still be read.
- `*Create` is the input model for creating the object. Its constraints match the database columns.
- `*Update` is the input model for updating the object. Its fields default to `OMITTED`, so the client can leave any of them out. Write it with `model_dump(exclude_unset=True)`, so fields that weren't sent aren't written, and don't read its attributes directly.
- A nullable field is `X | None`, with no default on responses and `= None` on `*Update` models.

These are not strictly required, and are not the only possible configuration for the models, but it is recommended to stay similar to it.

Note the use of `Annotated` to define the specific `Field` restrictions. This is the recommended way to configure these, and the alias lets the input models share them.

Order the classes in sections: types, then responses, then requests.

# Views

The views are where endpoints are defined.

They are plain functions on an `APIRouter`. The database session is passed in as a parameter, using the `DatabaseDep` alias from `db/connection.py`, and handed to the repository functions.

Following our `entry` examples, this is the `view.py` associated.

```py
from fastapi import APIRouter, status

from areas.entries.repository import add_entry
from core.responses import CONFLICT
from db.connection import DatabaseDep
from db.tables import Entry

from .models import EntryCreate, EntryPublic

router = APIRouter()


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
```

- Paths have no trailing slash (`""`, not `"/"`). FastAPI redirects between the two forms, so a mixed-up path would still answer instead of failing.
- `session.commit()` goes at the end of endpoints that write. Endpoints that only read don't commit.

- `response_model` is the class from `.models` that exposes any information that should be visible to the bot. The function itself can return the SQLAlchemy table object directly, and FastAPI converts it.<br/>
- `summary` is a basic summary of the endpoint's function.
- `responses` documents any extra responses the endpoint can return (like `CONFLICT` for a 409), using the shared definitions in `core/responses.py`. These get typed in the generated typescript too. Combine them with `|`, e.g. `responses=CONFLICT | NOT_FOUND`. The API key errors are already added to every route in `core/router.py`.
- The endpoint's openapi name (its "operation ID") is generated automatically from the function name in camelCase (`create_entry` -> `createEntry`). This is what the resulting function will be named when generated into typescript, so function names must be unique across all endpoints. To override it, pass `operation_id=` to the route decorator.

Endpoints should be plain `def` functions, not `async def`, since the database session is blocking. FastAPI runs `def` endpoints in a threadpool so they don't block the server.

# Alembic (Database Migrations)

Database migrations are handled by Alembic.

Any time a change is made to the `tables.py` definitions for the database tables, it can be autogenerated as a migration by running `just api revise <revision_message>`.

Migrations are applied automatically when the API starts, so in `just dev` a new migration is applied as soon as it's created. To apply them manually, run `just api migrate`.

The template's migrations are only copied when a bot is created. `copier update` never changes them, so each bot owns its migration history. When a template update changes `tables.py`, run `just api revise <revision_message>` in the bot to generate the matching migration.

To undo the last (one) revision, you can run `just api rollback`.

`migrate` and `rollback` run against the Docker database, so the bot and API must be running.

For more advanced usage, reference the alembic docs to use the commands directly.

> [!Warning]
> If there is important data in the database, it is highly recommended to manually review the generated revisions in the `./api/alembic/versions` directory before running them.

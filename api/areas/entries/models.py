from typing import Annotated

from pydantic import BaseModel, Field

from core.types import OMITTED

# Types ##### ----->

# Matches the column, String(45)
EntryName = Annotated[str, Field(max_length=45)]


# Responses ##### ----->


# No constraints on public models
class EntryPublic(BaseModel):
    id: int
    name: str


# Requests ##### ----->


# Constraints on input models match database
class EntryCreate(BaseModel):
    name: EntryName


# Write with model_dump(exclude_unset=True), so fields that aren't set aren't written.
class EntryUpdate(BaseModel):
    name: EntryName = OMITTED

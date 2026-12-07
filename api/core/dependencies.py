import hashlib
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from sqlalchemy import select

from core.responses import ErrorResponse, Responses
from db.connection import DatabaseDep
from db.tables import APIKey

api_key_schema = APIKeyHeader(name="api-key", auto_error=False)
ApiKeyValueDep = Annotated[str | None, Depends(api_key_schema)]

API_KEY_RESPONSES: Responses = {
    401: {"model": ErrorResponse, "description": "API key missing or invalid."},
}


# Keys are random, so a plain SHA-256 is enough
def hash_api_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def api_key_auth(session: DatabaseDep, api_key: ApiKeyValueDep) -> None:
    if not api_key or not session.scalar(
        select(APIKey.id).where(APIKey.key_hash == hash_api_key(api_key))
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "APIKey"},
        )

import logging
import sqlite3
from typing import Annotated

from fastapi import Depends
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

logger = logging.getLogger(__name__)


class DatabaseSettings(BaseSettings):
    database_uri: str = "sqlite:///database.db"

    model_config = SettingsConfigDict(env_file="envs/.env", env_file_encoding="utf-8")


settings = DatabaseSettings()

# echo can be turned on to inspect all SQL being executed
engine = create_engine(settings.database_uri, echo=False)


# SQLite ignores FK constraints by default, must be asked every session.
@event.listens_for(engine, "connect")
def _sqlite_pragmas(dbapi_conn, _record):
    if isinstance(dbapi_conn, sqlite3.Connection):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# expire_on_commit=False makes objects not require another fetch when committed.
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def get_session():
    with SessionLocal() as session:
        yield session


# scope="function" makes it end the session after the function returns, not after
# the response sends.
DatabaseDep = Annotated[Session, Depends(get_session, scope="function")]

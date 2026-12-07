import secrets
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.dependencies import hash_api_key
from db.connection import engine
from db.tables import APIKey


def main():
    # Purpose can have spaces, so join all args. Default purpose is "bot"
    purpose = " ".join(sys.argv[1:]) or "bot"

    # Only the hash is stored, so the print here is the only chance to copy the key
    key = secrets.token_urlsafe(32)

    with Session(engine) as session:
        api_key = session.scalar(select(APIKey).where(APIKey.purpose == purpose))
        refreshed = api_key is not None

        if api_key is None:
            api_key = APIKey(purpose=purpose)
            session.add(api_key)

        api_key.key_hash = hash_api_key(key)
        session.commit()

        if refreshed:
            print(
                f"Refreshed API Key for '{purpose}', "
                f"please update the bot client: {key}"
            )
        else:
            print(f"New API Key for '{purpose}': {key}")


if __name__ == "__main__":
    main()

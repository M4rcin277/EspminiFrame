import secrets

from app import db
from app.config import Settings


def page_key_is_valid(settings: Settings, key: str) -> bool:
    frame = db.get_frame(settings.db_file)
    return is_same(key, frame["page_key"])


def token_is_valid(settings: Settings, token: str) -> bool:
    frame = db.get_frame(settings.db_file)
    return is_same(token, frame["frame_token"])


# po zmianie klucza stary link przestaje działać
def new_page_key(settings: Settings) -> str:
    key = secrets.token_urlsafe(32)
    db.update_frame(settings.db_file, {"page_key": key})
    return key


def is_same(given: str, expected: str) -> bool:
    return secrets.compare_digest(given.encode(), expected.encode())

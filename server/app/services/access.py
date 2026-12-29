import secrets
import socket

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


# link, który można otworzyć na telefonie
def page_link(settings: Settings) -> str:
    frame = db.get_frame(settings.db_file)
    address = "localhost"
    if settings.host != "127.0.0.1":
        address = local_address()
    return f"http://{address}:{settings.port}/page/{frame['page_key']}/"


# adres komputera w sieci
def local_address() -> str:
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # niczego nie wysyła, tylko wybiera kartę sieciową
        probe.connect(("192.0.2.1", 9))
        return probe.getsockname()[0]
    except OSError:
        return "localhost"
    finally:
        probe.close()

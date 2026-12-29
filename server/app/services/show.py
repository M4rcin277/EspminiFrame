import random
from datetime import datetime, timezone
from pathlib import Path

from app import db
from app.config import Settings
from app.errors import UserError
from app.services import photos

# po tym czasie ramka jest uznana za wyłączoną
OFFLINE_AFTER_S = 15


# stan ramki dla strony
def frame_state(settings: Settings) -> dict:
    frame = db.get_frame(settings.db_file)
    silence_s = seconds_since(frame["last_seen"])
    online = silence_s is not None and silence_s < OFFLINE_AFTER_S
    return {
        "name": frame["name"],
        "interval_s": frame["interval_s"],
        "order_mode": frame["order_mode"],
        "playing": bool(frame["playing"]),
        "brightness": frame["brightness"],
        "online": online,
        "last_seen": frame["last_seen"],
        "current_photo_id": frame["current_photo_id"],
        "shown_for_s": seconds_since(frame["current_since"]),
    }


def seconds_since(moment: str | None) -> int | None:
    if moment is None:
        return None
    passed = datetime.now(timezone.utc) - datetime.fromisoformat(moment)
    return int(passed.total_seconds())


def change_settings(settings: Settings, changes: dict) -> None:
    db.update_frame(settings.db_file, changes)


def show_photo(settings: Settings, photo_id: int) -> None:
    photos.find_photo(settings, photo_id)
    db.show_photo(settings.db_file, photo_id)


def step(settings: Settings, direction: int) -> None:
    # następne (1) albo poprzednie (-1)
    ids = []
    for photo in db.list_photos(settings.db_file):
        if photo["in_show"]:
            ids.append(photo["id"])
    if len(ids) == 0:
        raise UserError(409, "empty_show", "W pokazie nie ma żadnego zdjęcia.")

    frame = db.get_frame(settings.db_file)
    if frame["order_mode"] == "random":
        photo_id = random_photo(ids, frame["current_photo_id"])
    else:
        photo_id = neighbour(ids, frame["current_photo_id"], direction)
    db.show_photo(settings.db_file, photo_id)


def random_photo(ids: list[int], current: int | None) -> int:
    if current in ids and len(ids) > 1:
        ids.remove(current)
    return random.choice(ids)


# po ostatnim zdjęciu wraca do pierwszego
def neighbour(ids: list[int], current: int | None, direction: int) -> int:
    if current not in ids:
        return ids[0]
    position = ids.index(current) + direction
    return ids[position % len(ids)]


# odpowiedź dla ramki: ustawienia, polecenie i lista zdjęć
def sync(settings: Settings, current_photo_id: int | None) -> dict:
    save_contact(settings, current_photo_id)
    frame = db.get_frame(settings.db_file)
    return {
        "interval_s": frame["interval_s"],
        "order_mode": frame["order_mode"],
        "playing": bool(frame["playing"]),
        "brightness": frame["brightness"],
        "show": {"nr": frame["show_nr"], "photo_id": frame["show_photo_id"]},
        "photos": photos_for_frame(settings),
    }


# zapisuje, kiedy ramka się odezwała i co pokazuje
def save_contact(settings: Settings, current_photo_id: int | None) -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    changes = {"last_seen": now}

    frame = db.get_frame(settings.db_file)
    if frame["current_photo_id"] != current_photo_id:
        changes["current_photo_id"] = current_photo_id
        changes["current_since"] = now
    db.update_frame(settings.db_file, changes)


def photos_for_frame(settings: Settings) -> list[dict]:
    result = []
    for row in db.list_photos(settings.db_file):
        if row["frame_sha256"] == "":
            continue
        photo = {
            "id": row["id"],
            "sha256": row["frame_sha256"],
            "in_show": bool(row["in_show"]),
        }
        result.append(photo)
    return result


def frame_file(settings: Settings, photo_id: int) -> Path:
    photo = photos.find_photo(settings, photo_id)
    return photos.frame_file_path(settings, photo["original_file"])

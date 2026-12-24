import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import db
from app.config import Settings
from app.errors import UserError
from app.services import photos

# po tym czasie ramka jest uznana za wyłączoną
OFFLINE_AFTER = timedelta(seconds=15)


def frame_state(settings: Settings) -> dict:
    frame = db.get_frame(settings.db_file)
    silence = time_since(frame["last_seen"])
    shown_for = time_since(frame["current_since"])
    return {
        "name": frame["name"],
        "interval_s": frame["interval_s"],
        "order_mode": frame["order_mode"],
        "playing": bool(frame["playing"]),
        "online": silence is not None and silence < OFFLINE_AFTER,
        "last_seen": frame["last_seen"],
        "current_photo_id": frame["current_photo_id"],
        "shown_for_s": None if shown_for is None else int(shown_for.total_seconds()),
    }


def time_since(moment: str | None) -> timedelta | None:
    if moment is None:
        return None
    return datetime.now(timezone.utc) - datetime.fromisoformat(moment)


def change_settings(settings: Settings, changes: dict) -> None:
    if changes:
        db.update_frame(settings.db_file, **changes)


def show_photo(settings: Settings, photo_id: int) -> None:
    photos.find_photo(settings, photo_id)
    db.show_photo(settings.db_file, photo_id)


def step(settings: Settings, direction: int) -> None:
    # następne (1) albo poprzednie (-1)
    frame = db.get_frame(settings.db_file)
    ids = [row["id"] for row in db.list_photos(settings.db_file) if row["in_show"]]
    if not ids:
        raise UserError(409, "empty_show", "W pokazie nie ma żadnego zdjęcia.")

    current = frame["current_photo_id"]
    others = [photo_id for photo_id in ids if photo_id != current]
    if frame["order_mode"] == "random" and others:
        photo_id = random.choice(others)
    elif current in ids:
        photo_id = ids[(ids.index(current) + direction) % len(ids)]
    else:
        photo_id = ids[0]
    db.show_photo(settings.db_file, photo_id)


def sync(settings: Settings, current_photo_id: int | None) -> dict:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if db.get_frame(settings.db_file)["current_photo_id"] != current_photo_id:
        db.update_frame(
            settings.db_file, current_photo_id=current_photo_id, current_since=now
        )
    db.update_frame(settings.db_file, last_seen=now)
    frame = db.get_frame(settings.db_file)
    return {
        "interval_s": frame["interval_s"],
        "order_mode": frame["order_mode"],
        "playing": bool(frame["playing"]),
        "show": {"nr": frame["show_nr"], "photo_id": frame["show_photo_id"]},
        "photos": [
            {"id": row["id"], "sha256": row["frame_sha256"], "in_show": bool(row["in_show"])}
            for row in db.list_photos(settings.db_file)
            if row["frame_sha256"]
        ],
    }


def frame_file(settings: Settings, photo_id: int) -> Path:
    photo = photos.find_photo(settings, photo_id)
    return photos.frame_file_path(settings, photo["original_file"])

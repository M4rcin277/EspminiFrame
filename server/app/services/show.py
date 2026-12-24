from app import db
from app.config import Settings


def frame_state(settings: Settings) -> dict:
    frame = db.get_frame(settings.db_file)
    return {
        "name": frame["name"],
        "interval_s": frame["interval_s"],
        "order_mode": frame["order_mode"],
        "playing": bool(frame["playing"]),
    }


def change_settings(settings: Settings, changes: dict) -> None:
    if changes:
        db.update_frame(settings.db_file, **changes)

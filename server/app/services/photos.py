import logging
import secrets
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO

from app import db, images
from app.config import Settings

log = logging.getLogger("uvicorn.error")


class PhotoError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def add_photo(settings: Settings, name: str, file: BinaryIO, size: int) -> int:
    if size > settings.max_file_bytes:
        limit = settings.max_file_bytes // (1024 * 1024)
        raise PhotoError(413, "file_too_big", f"Plik jest za duży. Limit to {limit} MB.")

    try:
        extension = images.check_image(file, settings.max_pixels)
    except images.TooManyPixels:
        raise PhotoError(413, "too_many_pixels", "Zdjęcie ma za duże wymiary.")
    except images.UnreadableImage:
        raise PhotoError(415, "unreadable", "To nie jest poprawne zdjęcie JPG ani PNG.")

    original = settings.originals_dir / f"{secrets.token_hex(16)}{extension}"
    preview = preview_path(settings, original.name)
    try:
        file.seek(0)
        with original.open("wb") as target:
            shutil.copyfileobj(file, target)
        images.make_preview(original, preview)
        added_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        photo_id = db.add_photo(settings.db_file, name, original.name, added_at)
    except Exception:
        original.unlink(missing_ok=True)
        preview.unlink(missing_ok=True)
        raise

    log.info("Dodano zdjęcie %s", photo_id)
    return photo_id


def list_photos(settings: Settings) -> list[dict]:
    return [
        {"id": row["id"], "name": row["name"], "added_at": row["added_at"]}
        for row in db.list_photos(settings.db_file)
    ]


def delete_photo(settings: Settings, photo_id: int) -> None:
    photo = find_photo(settings, photo_id)
    db.delete_photo(settings.db_file, photo_id)
    (settings.originals_dir / photo["original_file"]).unlink(missing_ok=True)
    preview_path(settings, photo["original_file"]).unlink(missing_ok=True)
    log.info("Usunięto zdjęcie %s", photo_id)


def get_preview(settings: Settings, photo_id: int) -> Path:
    return preview_path(settings, find_photo(settings, photo_id)["original_file"])


def preview_path(settings: Settings, original_file: str) -> Path:
    return (settings.previews_dir / original_file).with_suffix(".jpg")


def find_photo(settings: Settings, photo_id: int):
    photo = db.get_photo(settings.db_file, photo_id)
    if photo is None:
        raise PhotoError(404, "not_found", "Nie ma już takiego zdjęcia.")
    return photo

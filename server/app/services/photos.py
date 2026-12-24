import hashlib
import io
import logging
import secrets
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO

from app import db, images
from app.config import Settings
from app.errors import UserError
from app.images import Crop

log = logging.getLogger("uvicorn.error")


def add_photo(settings: Settings, name: str, file: BinaryIO, size: int) -> int:
    if size > settings.max_file_bytes:
        raise UserError(413, "file_too_big", too_big_message(settings))

    try:
        extension = images.check_image(file, settings.max_pixels)
    except images.TooManyPixels:
        raise UserError(413, "too_many_pixels", "Zdjęcie ma za duże wymiary.")
    except images.UnreadableImage:
        raise UserError(415, "unreadable", "To nie jest poprawne zdjęcie JPG ani PNG.")

    original = settings.originals_dir / f"{secrets.token_hex(16)}{extension}"
    try:
        file.seek(0)
        with original.open("wb") as target:
            shutil.copyfileobj(file, target)
        sha256 = make_files(settings, original.name, Crop())
        added_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        photo_id = db.add_photo(settings.db_file, name, original.name, added_at, sha256)
        db.show_photo(settings.db_file, photo_id)
    except Exception:
        remove_files(settings, original.name)
        raise

    log.info("Dodano zdjęcie %s", photo_id)
    return photo_id


def too_big_message(settings: Settings) -> str:
    return f"Plik jest za duży. Limit to {settings.max_file_bytes // (1024 * 1024)} MB."


def list_photos(settings: Settings) -> list[dict]:
    return [
        {
            "id": row["id"],
            "name": row["name"],
            "added_at": row["added_at"],
            "in_show": bool(row["in_show"]),
            "crop": vars(crop_of(row)),
            "version": row["frame_sha256"][:8],
        }
        for row in db.list_photos(settings.db_file)
    ]


def set_in_show(settings: Settings, photo_id: int, in_show: bool) -> None:
    find_photo(settings, photo_id)
    db.update_photo(settings.db_file, photo_id, in_show=in_show)


def change_crop(settings: Settings, photo_id: int, crop: Crop) -> None:
    find_photo(settings, photo_id)
    # pusta suma = pliki do zrobienia
    db.update_photo(
        settings.db_file,
        photo_id,
        crop_mode=crop.mode,
        crop_x=crop.x,
        crop_y=crop.y,
        crop_zoom=crop.zoom,
        frame_sha256="",
    )
    make_missing_files(settings)


def make_missing_files(settings: Settings) -> None:
    for row in db.list_photos(settings.db_file):
        if row["frame_sha256"]:
            continue
        try:
            sha256 = make_files(settings, row["original_file"], crop_of(row))
        except OSError:
            log.exception("Nie udało się przygotować zdjęcia %s", row["id"])
            continue
        db.update_photo(settings.db_file, row["id"], frame_sha256=sha256)


def try_crop(settings: Settings, photo_id: int, crop: Crop) -> bytes:
    photo = find_photo(settings, photo_id)
    preview = io.BytesIO()
    image = images.open_upright(settings.originals_dir / photo["original_file"])
    images.make_preview(image, crop, preview)
    return preview.getvalue()


def delete_photo(settings: Settings, photo_id: int) -> None:
    photo = find_photo(settings, photo_id)
    db.delete_photo(settings.db_file, photo_id)
    remove_files(settings, photo["original_file"])
    log.info("Usunięto zdjęcie %s", photo_id)


def get_preview(settings: Settings, photo_id: int) -> Path:
    return preview_path(settings, find_photo(settings, photo_id)["original_file"])


def make_files(settings: Settings, original_file: str, crop: Crop) -> str:
    image = images.open_upright(settings.originals_dir / original_file)
    images.make_preview(image, crop, preview_path(settings, original_file))
    pixels = images.make_frame_pixels(image, crop)
    frame_file_path(settings, original_file).write_bytes(pixels)
    return hashlib.sha256(pixels).hexdigest()


def remove_files(settings: Settings, original_file: str) -> None:
    (settings.originals_dir / original_file).unlink(missing_ok=True)
    preview_path(settings, original_file).unlink(missing_ok=True)
    frame_file_path(settings, original_file).unlink(missing_ok=True)


def preview_path(settings: Settings, original_file: str) -> Path:
    return (settings.previews_dir / original_file).with_suffix(".jpg")


def frame_file_path(settings: Settings, original_file: str) -> Path:
    return (settings.frame_files_dir / original_file).with_suffix(".565")


def crop_of(photo) -> Crop:
    return Crop(photo["crop_mode"], photo["crop_x"], photo["crop_y"], photo["crop_zoom"])


def find_photo(settings: Settings, photo_id: int):
    photo = db.get_photo(settings.db_file, photo_id)
    if photo is None:
        raise UserError(404, "not_found", "Nie ma już takiego zdjęcia.")
    return photo

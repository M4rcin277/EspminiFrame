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


# sprawdza plik, zapisuje go, robi wersję dla ramki i dodaje do bazy
def add_photo(settings: Settings, name: str, file: BinaryIO, size: int) -> int:
    extension = check_file(settings, file, size)
    original_file = secrets.token_hex(16) + extension

    try:
        save_original(settings, original_file, file)
        sha256 = make_files(settings, original_file, Crop())
        added_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        photo_id = db.add_photo(settings.db_file, name, original_file, added_at, sha256)
        db.show_photo(settings.db_file, photo_id)
    except Exception:
        remove_files(settings, original_file)
        raise

    log.info("Dodano zdjęcie %s", photo_id)
    return photo_id


def check_file(settings: Settings, file: BinaryIO, size: int) -> str:
    if size > settings.max_file_bytes:
        raise UserError(413, "file_too_big", too_big_message(settings))
    try:
        return images.check_image(file, settings.max_pixels)
    except images.TooManyPixels:
        raise UserError(413, "too_many_pixels", "Zdjęcie ma za duże wymiary.")
    except images.UnreadableImage:
        raise UserError(415, "unreadable", "To nie jest poprawne zdjęcie JPG ani PNG.")


def save_original(settings: Settings, original_file: str, file: BinaryIO) -> None:
    file.seek(0)
    path = settings.originals_dir / original_file
    with path.open("wb") as target:
        shutil.copyfileobj(file, target)


def too_big_message(settings: Settings) -> str:
    limit_mb = settings.max_file_bytes // (1024 * 1024)
    return f"Plik jest za duży. Limit to {limit_mb} MB."


# zamienia wiersze z bazy na dane dla strony
def list_photos(settings: Settings) -> list[dict]:
    result = []
    for row in db.list_photos(settings.db_file):
        photo = {
            "id": row["id"],
            "name": row["name"],
            "added_at": row["added_at"],
            "in_show": bool(row["in_show"]),
            "crop": {
                "mode": row["crop_mode"],
                "x": row["crop_x"],
                "y": row["crop_y"],
                "zoom": row["crop_zoom"],
            },
            "version": row["frame_sha256"][:8],
        }
        result.append(photo)
    return result


def set_in_show(settings: Settings, photo_id: int, in_show: bool) -> None:
    find_photo(settings, photo_id)
    db.update_photo(settings.db_file, photo_id, {"in_show": in_show})


def change_crop(settings: Settings, photo_id: int, crop: Crop) -> None:
    find_photo(settings, photo_id)
    changes = {
        "frame_sha256": "",  # pusta suma = pliki do zrobienia
        "crop_mode": crop.mode,
        "crop_x": crop.x,
        "crop_y": crop.y,
        "crop_zoom": crop.zoom,
    }
    db.update_photo(settings.db_file, photo_id, changes)
    make_missing_files(settings)


# robi pliki zdjęć, które ich jeszcze nie mają
def make_missing_files(settings: Settings) -> None:
    for row in db.list_photos(settings.db_file):
        if row["frame_sha256"] == "":
            remake_files(settings, row)


def remake_files(settings: Settings, photo) -> None:
    try:
        sha256 = make_files(settings, photo["original_file"], saved_crop(photo))
        db.update_photo(settings.db_file, photo["id"], {"frame_sha256": sha256})
    except OSError:
        log.exception("Nie udało się przygotować zdjęcia %s", photo["id"])


def try_crop(settings: Settings, photo_id: int, crop: Crop) -> bytes:
    photo = find_photo(settings, photo_id)
    image = images.open_upright(settings.originals_dir / photo["original_file"])
    preview = io.BytesIO()
    images.make_preview(image, crop, preview)
    return preview.getvalue()


def delete_photo(settings: Settings, photo_id: int) -> None:
    photo = find_photo(settings, photo_id)
    db.delete_photo(settings.db_file, photo_id)
    remove_files(settings, photo["original_file"])
    log.info("Usunięto zdjęcie %s", photo_id)


def get_preview(settings: Settings, photo_id: int) -> Path:
    photo = find_photo(settings, photo_id)
    return preview_path(settings, photo["original_file"])


# z oryginału robi podgląd na stronę i plik dla ramki
def make_files(settings: Settings, original_file: str, crop: Crop) -> str:
    image = images.open_upright(settings.originals_dir / original_file)
    images.make_preview(image, crop, preview_path(settings, original_file))
    pixels = images.make_frame_pixels(image, crop)
    frame_file_path(settings, original_file).write_bytes(pixels)
    return hashlib.sha256(pixels).hexdigest()


def remove_files(settings: Settings, original_file: str) -> None:
    original_path = settings.originals_dir / original_file
    original_path.unlink(missing_ok=True)
    preview_path(settings, original_file).unlink(missing_ok=True)
    frame_file_path(settings, original_file).unlink(missing_ok=True)


def preview_path(settings: Settings, original_file: str) -> Path:
    path = settings.previews_dir / original_file
    return path.with_suffix(".jpg")


def frame_file_path(settings: Settings, original_file: str) -> Path:
    path = settings.frame_files_dir / original_file
    return path.with_suffix(".565")


def saved_crop(photo) -> Crop:
    return Crop(photo["crop_mode"], photo["crop_x"], photo["crop_y"], photo["crop_zoom"])


def find_photo(settings: Settings, photo_id: int):
    photo = db.get_photo(settings.db_file, photo_id)
    if photo is None:
        raise UserError(404, "not_found", "Nie ma już takiego zdjęcia.")
    return photo

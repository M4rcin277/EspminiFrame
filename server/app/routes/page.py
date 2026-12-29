from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

from app.config import WEB_DIR
from app.images import Crop
from app.services import access, photos, show

PAGE_HEADERS = {
    # nie wysyła klucza innym stronom
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data: blob:",
}


# bez dobrego klucza w adresie strona się nie otworzy
def check_key(request: Request, key: str) -> None:
    if not access.page_key_is_valid(request.app.state.settings, key):
        raise HTTPException(404)


router = APIRouter(prefix="/page/{key}", dependencies=[Depends(check_key)])


# klasy poniżej opisują, co strona może wysłać
class SettingsChange(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(None, min_length=1, max_length=30)
    interval_s: Literal[30, 60, 300, 3600] = None
    order_mode: Literal["newest", "random"] = None
    brightness: int = Field(None, ge=10, le=100)


class ShowCommand(BaseModel):
    action: Literal["photo", "next", "prev", "play", "pause"]
    id: int = None


class CropChange(BaseModel):
    mode: Literal["fill", "whole"] = "fill"
    x: int = Field(50, ge=0, le=100)
    y: int = Field(50, ge=0, le=100)
    zoom: int = Field(100, ge=100, le=300)


def make_crop(change: CropChange) -> Crop:
    return Crop(change.mode, change.x, change.y, change.zoom)


class PhotoChange(BaseModel):
    in_show: bool = None
    crop: CropChange = None


@router.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html", headers=PAGE_HEADERS)


@router.get("/api/link")
def get_link(request: Request):
    return {"link": access.page_link(request.app.state.settings)}


@router.post("/api/new-link")
def new_link(request: Request):
    return {"key": access.new_page_key(request.app.state.settings)}


# strona pyta o to co 3 sekundy
@router.get("/api/state")
def get_state(request: Request):
    settings = request.app.state.settings
    return {"frame": show.frame_state(settings), "photos": photos.list_photos(settings)}


@router.patch("/api/settings", status_code=204)
def change_settings(request: Request, change: SettingsChange):
    changes = change.model_dump(exclude_unset=True)
    show.change_settings(request.app.state.settings, changes)


@router.post("/api/show", status_code=204)
def control_show(request: Request, command: ShowCommand):
    settings = request.app.state.settings
    if command.action == "photo":
        show.show_photo(settings, command.id)
    elif command.action == "next":
        show.step(settings, 1)
    elif command.action == "prev":
        show.step(settings, -1)
    elif command.action == "play":
        show.change_settings(settings, {"playing": True})
    elif command.action == "pause":
        show.change_settings(settings, {"playing": False})


@router.post("/api/photos", status_code=201)
def add_photo(request: Request, file: UploadFile):
    name = "Zdjęcie"
    if file.filename:
        name = Path(file.filename).stem
    photo_id = photos.add_photo(request.app.state.settings, name, file.file, file.size)
    return {"id": photo_id}


@router.get("/api/photos/{photo_id}/preview")
def get_preview(request: Request, photo_id: int):
    return FileResponse(photos.get_preview(request.app.state.settings, photo_id))


# podgląd kadru, niczego nie zapisuje
@router.get("/api/photos/{photo_id}/try-crop")
def try_crop(request: Request, photo_id: int, crop: CropChange = Query()):
    content = photos.try_crop(request.app.state.settings, photo_id, make_crop(crop))
    return Response(content, media_type="image/jpeg")


@router.patch("/api/photos/{photo_id}", status_code=204)
def change_photo(request: Request, photo_id: int, change: PhotoChange):
    settings = request.app.state.settings
    if change.in_show is not None:
        photos.set_in_show(settings, photo_id, change.in_show)
    if change.crop is not None:
        photos.change_crop(settings, photo_id, make_crop(change.crop))


@router.delete("/api/photos/{photo_id}", status_code=204)
def delete_photo(request: Request, photo_id: int):
    photos.delete_photo(request.app.state.settings, photo_id)

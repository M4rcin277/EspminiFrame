from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, StringConstraints

from app.config import WEB_DIR
from app.images import Crop
from app.services import access, photos, show

PAGE_HEADERS = {
    # nie wysyła klucza innym stronom
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data: blob:",
}


def check_key(request: Request, key: str) -> None:
    if not access.page_key_is_valid(request.app.state.settings, key):
        raise HTTPException(404)


router = APIRouter(prefix="/r/{key}", dependencies=[Depends(check_key)])


class SettingsChange(BaseModel):
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=30)
    ] = None
    interval_s: Literal[10, 30, 60, 300] = None
    order_mode: Literal["newest", "random"] = None


class ShowCommand(BaseModel):
    action: Literal["photo", "next", "prev", "play", "pause"]
    id: int = None


class CropChange(BaseModel):
    mode: Literal["fill", "whole"] = "fill"
    x: int = Field(50, ge=0, le=100)
    y: int = Field(50, ge=0, le=100)
    zoom: int = Field(100, ge=100, le=300)


class PhotoChange(BaseModel):
    in_show: bool = None
    crop: CropChange = None


@router.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html", headers=PAGE_HEADERS)


@router.post("/api/new-link")
def new_link(request: Request):
    return {"key": access.new_page_key(request.app.state.settings)}


@router.get("/api/state")
def get_state(request: Request):
    settings = request.app.state.settings
    return {"frame": show.frame_state(settings), "photos": photos.list_photos(settings)}


@router.patch("/api/settings", status_code=204)
def change_settings(request: Request, change: SettingsChange):
    show.change_settings(request.app.state.settings, change.model_dump(exclude_unset=True))


@router.post("/api/show", status_code=204)
def control_show(request: Request, command: ShowCommand):
    settings = request.app.state.settings
    match command.action:
        case "photo":
            show.show_photo(settings, command.id)
        case "next":
            show.step(settings, 1)
        case "prev":
            show.step(settings, -1)
        case "play":
            show.change_settings(settings, {"playing": True})
        case "pause":
            show.change_settings(settings, {"playing": False})


@router.post("/api/photos", status_code=201)
def add_photo(request: Request, file: UploadFile):
    name = Path(file.filename or "").stem or "Zdjęcie"
    photo_id = photos.add_photo(request.app.state.settings, name, file.file, file.size)
    return {"id": photo_id}


@router.get("/api/photos/{photo_id}/preview")
def get_preview(request: Request, photo_id: int):
    return FileResponse(photos.get_preview(request.app.state.settings, photo_id))


@router.get("/api/photos/{photo_id}/try-crop")
def try_crop(request: Request, photo_id: int, crop: Annotated[CropChange, Query()]):
    content = photos.try_crop(request.app.state.settings, photo_id, Crop(**crop.model_dump()))
    return Response(content, media_type="image/jpeg")


@router.patch("/api/photos/{photo_id}", status_code=204)
def change_photo(request: Request, photo_id: int, change: PhotoChange):
    settings = request.app.state.settings
    if change.in_show is not None:
        photos.set_in_show(settings, photo_id, change.in_show)
    if change.crop is not None:
        photos.change_crop(settings, photo_id, Crop(**change.crop.model_dump()))


@router.delete("/api/photos/{photo_id}", status_code=204)
def delete_photo(request: Request, photo_id: int):
    photos.delete_photo(request.app.state.settings, photo_id)

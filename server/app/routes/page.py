from pathlib import Path

from fastapi import APIRouter, Request, UploadFile
from fastapi.responses import FileResponse

from app.services import photos

router = APIRouter(prefix="/api")


@router.post("/photos", status_code=201)
def add_photo(request: Request, file: UploadFile):
    name = Path(file.filename or "").stem or "Zdjęcie"
    photo_id = photos.add_photo(request.app.state.settings, name, file.file, file.size)
    return {"id": photo_id}


@router.get("/photos")
def list_photos(request: Request):
    return {"photos": photos.list_photos(request.app.state.settings)}


@router.get("/photos/{photo_id}/preview")
def get_preview(request: Request, photo_id: int):
    return FileResponse(photos.get_preview(request.app.state.settings, photo_id))


@router.delete("/photos/{photo_id}", status_code=204)
def delete_photo(request: Request, photo_id: int):
    photos.delete_photo(request.app.state.settings, photo_id)

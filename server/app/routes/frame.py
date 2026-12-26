from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.services import access, show


# każde zapytanie ramki musi mieć dobry token
def check_token(request: Request) -> None:
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    if not access.token_is_valid(request.app.state.settings, token):
        raise HTTPException(401)


router = APIRouter(prefix="/frame", dependencies=[Depends(check_token)])


class FrameStatus(BaseModel):
    photo_id: int | None = None


# ramka mówi, co pokazuje, i dostaje ustawienia z listą zdjęć
@router.post("/sync")
def sync(request: Request, status: FrameStatus):
    return show.sync(request.app.state.settings, status.photo_id)


# ramka pobiera tu gotowe zdjęcie
@router.get("/photos/{photo_id}")
def get_file(request: Request, photo_id: int):
    file = show.frame_file(request.app.state.settings, photo_id)
    return FileResponse(file, media_type="application/octet-stream")

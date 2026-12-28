from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from app import db

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/")
def open_page(request: Request):
    # bez klucza wchodzi tylko ten komputer
    if not is_this_computer(request):
        raise HTTPException(404)

    frame = db.get_frame(request.app.state.settings.db_file)
    return RedirectResponse(f"/page/{frame['page_key']}/", headers={"Cache-Control": "no-store"})


def is_this_computer(request: Request) -> bool:
    if request.client.host != "127.0.0.1":
        return False
    return request.url.hostname in ("localhost", "127.0.0.1")

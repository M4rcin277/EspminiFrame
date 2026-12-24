import mimetypes
import socket

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app import db
from app.config import WEB_DIR, Settings, load_settings
from app.errors import UserError
from app.routes import frame, page
from app.services import photos

# poprawny typ plików .js w Windows
mimetypes.add_type("text/javascript", ".js")

# zapas na dane formularza
FORM_EXTRA_BYTES = 64 * 1024


def create_app(settings: Settings) -> FastAPI:
    db.init_db(settings.db_file)
    for folder in (settings.originals_dir, settings.previews_dir, settings.frame_files_dir):
        folder.mkdir(exist_ok=True)
    photos.make_missing_files(settings)

    app = FastAPI(title="Ramka na zdjęcia")
    app.state.settings = settings

    @app.middleware("http")
    async def reject_big_requests(request, call_next):
        if request.method in ("POST", "PATCH"):
            size = request.headers.get("Content-Length", "")
            if not size.isdecimal():
                return error_response(411, "length_required", "Brak rozmiaru danych.")
            if int(size) > settings.max_file_bytes + FORM_EXTRA_BYTES:
                return error_response(413, "file_too_big", photos.too_big_message(settings))
        return await call_next(request)

    @app.exception_handler(UserError)
    def show_user_error(request, error: UserError):
        return error_response(error.status, error.code, error.message)

    @app.exception_handler(RequestValidationError)
    def show_validation_error(request, error: RequestValidationError):
        return error_response(422, "invalid", "Nieprawidłowe dane.")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/", include_in_schema=False)
    def open_page(request: Request):
        at_this_computer = (
            request.client.host == "127.0.0.1"
            and request.url.hostname in ("localhost", "127.0.0.1")
        )
        if not at_this_computer:
            raise HTTPException(404)
        key = db.get_frame(settings.db_file)["page_key"]
        return RedirectResponse(f"/r/{key}/", headers={"Cache-Control": "no-store"})

    app.include_router(page.router)
    app.include_router(frame.router)
    for folder in ("css", "js", "fonts"):
        app.mount(f"/{folder}", StaticFiles(directory=WEB_DIR / folder))
    return app


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": code, "message": message}, status)


def local_address() -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            # niczego nie wysyła, tylko wybiera kartę sieciową
            probe.connect(("192.0.2.1", 9))
            return probe.getsockname()[0]
        except OSError:
            return "localhost"


def print_links(settings: Settings) -> None:
    # print, bo klucze nie mogą być w logu
    row = db.get_frame(settings.db_file)
    path = f":{settings.port}/r/{row['page_key']}/"
    print(f"Na tym komputerze: http://localhost:{settings.port}")
    if settings.host != "127.0.0.1":
        print(f"Na telefonie:      http://{local_address()}{path}")
    # znak = jest potrzebny, gdy token zaczyna się od -
    print(f"Udawana ramka:     --token={row['frame_token']}", flush=True)


if __name__ == "__main__":
    settings = load_settings()
    app = create_app(settings)
    print_links(settings)
    # bez logu adresów, bo jest w nich klucz
    uvicorn.run(app, host=settings.host, port=settings.port, access_log=False)

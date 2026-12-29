import mimetypes

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app import db
from app.config import WEB_DIR, Settings, load_settings
from app.errors import UserError
from app.routes import frame, page, start
from app.services import access, photos

# poprawny typ plików .js w Windows
mimetypes.add_type("text/javascript", ".js")

# zapas na dane formularza
FORM_EXTRA_BYTES = 64 * 1024


# składa serwer: baza, obsługa błędów, adresy i pliki strony
def create_app(settings: Settings) -> FastAPI:
    prepare_data(settings)

    app = FastAPI(title="Ramka na zdjęcia")
    app.state.settings = settings

    app.middleware("http")(reject_big_requests)
    app.middleware("http")(check_for_new_files)
    app.add_exception_handler(UserError, show_user_error)
    app.add_exception_handler(RequestValidationError, show_validation_error)

    app.include_router(start.router)
    app.include_router(page.router)
    app.include_router(frame.router)
    app.mount("/css", StaticFiles(directory=WEB_DIR / "css"))
    app.mount("/js", StaticFiles(directory=WEB_DIR / "js"))
    app.mount("/fonts", StaticFiles(directory=WEB_DIR / "fonts"))
    return app


def prepare_data(settings: Settings) -> None:
    db.init_db(settings.db_file)
    settings.originals_dir.mkdir(exist_ok=True)
    settings.previews_dir.mkdir(exist_ok=True)
    settings.frame_files_dir.mkdir(exist_ok=True)
    photos.make_missing_files(settings)


# odrzuca za duży plik, zanim serwer go odbierze
async def reject_big_requests(request: Request, call_next):
    if request.method in ("POST", "PATCH"):
        settings = request.app.state.settings
        size = request.headers.get("Content-Length", "")
        if not size.isdecimal():
            return error_response(411, "length_required", "Brak rozmiaru danych.")
        if int(size) > settings.max_file_bytes + FORM_EXTRA_BYTES:
            return error_response(413, "file_too_big", photos.too_big_message(settings))
    return await call_next(request)


# bez tego przeglądarka po zmianach miesza nowy HTML ze starym CSS
async def check_for_new_files(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("Cache-Control", "no-cache")
    return response


def show_user_error(request: Request, error: UserError) -> JSONResponse:
    return error_response(error.status, error.code, error.message)


def show_validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
    return error_response(422, "invalid", "Nieprawidłowe dane.")


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": code, "message": message}, status)


def print_links(settings: Settings) -> None:
    # print, bo klucze nie mogą być w logu
    row = db.get_frame(settings.db_file)
    print(f"Na tym komputerze: http://localhost:{settings.port}")
    if settings.host != "127.0.0.1":
        print(f"Na telefonie:      {access.page_link(settings)}")
    # znak = jest potrzebny, gdy token zaczyna się od -
    print(f"Udawana ramka:     --token={row['frame_token']}", flush=True)


if __name__ == "__main__":
    settings = load_settings()
    app = create_app(settings)
    print_links(settings)
    # bez logu adresów, bo jest w nich klucz
    uvicorn.run(app, host=settings.host, port=settings.port, access_log=False)

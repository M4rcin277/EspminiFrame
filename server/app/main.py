import mimetypes

import uvicorn
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import WEB_DIR, Settings, load_settings
from app.db import init_db
from app.errors import UserError
from app.routes import frame, page
from app.services import photos

mimetypes.add_type("text/javascript", ".js")


def create_app(settings: Settings) -> FastAPI:
    init_db(settings.db_file)
    settings.originals_dir.mkdir(exist_ok=True)
    settings.previews_dir.mkdir(exist_ok=True)
    settings.frame_files_dir.mkdir(exist_ok=True)
    photos.make_missing_files(settings)

    app = FastAPI(title="Ramka na zdjęcia")
    app.state.settings = settings

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.exception_handler(UserError)
    def show_user_error(request, error: UserError):
        return JSONResponse({"error": error.code, "message": error.message}, error.status)

    @app.exception_handler(RequestValidationError)
    def show_validation_error(request, error: RequestValidationError):
        return JSONResponse({"error": "invalid", "message": "Nieprawidłowe dane."}, 422)

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(WEB_DIR / "index.html")

    app.include_router(page.router)
    app.include_router(frame.router)
    for folder in ("css", "js", "fonts"):
        app.mount(f"/{folder}", StaticFiles(directory=WEB_DIR / folder))
    return app


if __name__ == "__main__":
    settings = load_settings()
    uvicorn.run(create_app(settings), host="127.0.0.1", port=settings.port)

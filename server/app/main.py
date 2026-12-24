import mimetypes

import uvicorn
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import db
from app.config import WEB_DIR, Settings, load_settings
from app.errors import UserError
from app.routes import frame, page
from app.services import photos

mimetypes.add_type("text/javascript", ".js")


def create_app(settings: Settings) -> FastAPI:
    db.init_db(settings.db_file)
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
    app = create_app(settings)
    print(f"Token ramki: {db.get_frame(settings.db_file)['frame_token']}")
    uvicorn.run(app, host="127.0.0.1", port=settings.port)

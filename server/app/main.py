import mimetypes

import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import WEB_DIR, Settings, load_settings
from app.db import init_db
from app.routes import page
from app.services.photos import PhotoError

mimetypes.add_type("text/javascript", ".js")


def create_app(settings: Settings) -> FastAPI:
    init_db(settings.db_file)
    settings.originals_dir.mkdir(exist_ok=True)
    settings.previews_dir.mkdir(exist_ok=True)

    app = FastAPI(title="Ramka na zdjęcia")
    app.state.settings = settings

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.exception_handler(PhotoError)
    def show_photo_error(request, error: PhotoError):
        return JSONResponse({"error": error.code, "message": error.message}, error.status)

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(WEB_DIR / "index.html")

    app.include_router(page.router)
    for folder in ("css", "js", "fonts"):
        app.mount(f"/{folder}", StaticFiles(directory=WEB_DIR / folder))
    return app


if __name__ == "__main__":
    settings = load_settings()
    uvicorn.run(create_app(settings), host="127.0.0.1", port=settings.port)

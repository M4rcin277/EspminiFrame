import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.config import Settings, load_settings
from app.db import init_db
from app.routes import page
from app.services.photos import PhotoError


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

    app.include_router(page.router)
    return app


if __name__ == "__main__":
    settings = load_settings()
    uvicorn.run(create_app(settings), host="127.0.0.1", port=settings.port)

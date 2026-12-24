import uvicorn
from fastapi import FastAPI

from app.config import Settings, load_settings
from app.db import init_db


def create_app(settings: Settings) -> FastAPI:
    init_db(settings.db_file)

    app = FastAPI(title="Ramka na zdjęcia")
    app.state.settings = settings

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


if __name__ == "__main__":
    settings = load_settings()
    uvicorn.run(create_app(settings), host="127.0.0.1", port=settings.port)

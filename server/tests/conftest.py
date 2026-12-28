import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import db
from app.config import Settings
from app.main import create_app


# każdy test ma własny pusty folder i bazę
@pytest.fixture
def settings(tmp_path):
    return Settings(
        host="127.0.0.1",
        port=8000,
        data_dir=tmp_path / "data",
        max_file_bytes=1024 * 1024,
        max_pixels=1_000_000,
    )


@pytest.fixture
def client(settings):
    return TestClient(create_app(settings))


# adres strony z kluczem
@pytest.fixture
def page(client, settings):
    return f"/page/{db.get_frame(settings.db_file)['page_key']}"


@pytest.fixture
def make_image():

    def make(width=400, height=300, format="JPEG", color="red", **options):
        file = io.BytesIO()
        Image.new("RGB", (width, height), color).save(file, format, **options)
        return file.getvalue()

    return make

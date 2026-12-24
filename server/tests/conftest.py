import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def settings(tmp_path):
    return Settings(
        port=8000,
        data_dir=tmp_path / "data",
        max_file_bytes=1024 * 1024,
        max_pixels=1_000_000,
    )


@pytest.fixture
def client(settings):
    return TestClient(create_app(settings))

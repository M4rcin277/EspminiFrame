import pytest

from app.config import SERVER_DIR, load_settings


def test_example_config_is_valid():
    settings = load_settings(SERVER_DIR / "config.example.toml")

    assert settings.port == 8000
    assert settings.max_file_bytes == 20 * 1024 * 1024


def test_missing_config_gives_clear_message(tmp_path):
    with pytest.raises(SystemExit, match="config.example.toml"):
        load_settings(tmp_path / "config.toml")

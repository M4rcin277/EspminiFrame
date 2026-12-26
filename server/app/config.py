import tomllib
from dataclasses import dataclass
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = SERVER_DIR.parent / "web"


# ustawienia z config.toml, korzysta z nich cały serwer
@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    data_dir: Path
    max_file_bytes: int
    max_pixels: int

    @property
    def db_file(self) -> Path:
        return self.data_dir / "ramka.db"

    @property
    def originals_dir(self) -> Path:
        return self.data_dir / "originals"

    @property
    def previews_dir(self) -> Path:
        return self.data_dir / "previews"

    @property
    def frame_files_dir(self) -> Path:
        return self.data_dir / "frame"


def load_settings(path: Path = SERVER_DIR / "config.toml") -> Settings:
    if not path.exists():
        raise SystemExit(f"Brak pliku {path}. Skopiuj config.example.toml jako config.toml.")

    with path.open("rb") as file:
        data = tomllib.load(file)

    return Settings(
        host=data["server"]["host"],
        port=data["server"]["port"],
        data_dir=SERVER_DIR / data["folders"]["data"],
        max_file_bytes=data["limits"]["max_file_mb"] * 1024 * 1024,
        max_pixels=data["limits"]["max_megapixels"] * 1_000_000,
    )

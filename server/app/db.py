import sqlite3
from contextlib import closing
from pathlib import Path

SCHEMA_VERSION = 1

SCHEMA = """
CREATE TABLE photos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    original_file TEXT NOT NULL,
    added_at      TEXT NOT NULL
);
"""


def connect(db_file: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(db_file)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_file: Path) -> None:
    db_file.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(db_file)) as connection:
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            connection.executescript(
                f"BEGIN; {SCHEMA} PRAGMA user_version = {SCHEMA_VERSION}; COMMIT;"
            )
        elif version != SCHEMA_VERSION:
            raise RuntimeError(f"Baza ma wersję {version}, a program zna {SCHEMA_VERSION}.")


def add_photo(db_file: Path, name: str, original_file: str, added_at: str) -> int:
    with closing(connect(db_file)) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO photos (name, original_file, added_at) VALUES (?, ?, ?)",
            (name, original_file, added_at),
        )
        return cursor.lastrowid


def list_photos(db_file: Path) -> list[sqlite3.Row]:
    with closing(connect(db_file)) as connection:
        return connection.execute("SELECT * FROM photos ORDER BY id DESC").fetchall()


def get_photo(db_file: Path, photo_id: int) -> sqlite3.Row | None:
    with closing(connect(db_file)) as connection:
        return connection.execute("SELECT * FROM photos WHERE id = ?", (photo_id,)).fetchone()


def delete_photo(db_file: Path, photo_id: int) -> None:
    with closing(connect(db_file)) as connection, connection:
        connection.execute("DELETE FROM photos WHERE id = ?", (photo_id,))

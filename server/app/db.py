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

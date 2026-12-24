import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

# kolejne wersje bazy, nowe dopisuj na końcu
MIGRATIONS = [
    """
    CREATE TABLE photos (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        name          TEXT NOT NULL,
        original_file TEXT NOT NULL,
        added_at      TEXT NOT NULL
    );
    """,
    """
    CREATE TABLE frame (
        id               INTEGER PRIMARY KEY CHECK (id = 1),
        name             TEXT NOT NULL DEFAULT 'Moja ramka',
        interval_s       INTEGER NOT NULL DEFAULT 30,
        order_mode       TEXT NOT NULL DEFAULT 'newest',
        playing          INTEGER NOT NULL DEFAULT 1,
        show_photo_id    INTEGER,
        show_nr          INTEGER NOT NULL DEFAULT 0,
        current_photo_id INTEGER,
        last_seen        TEXT,
        page_key         TEXT NOT NULL,
        frame_token      TEXT NOT NULL
    );
    """,
    """
    ALTER TABLE photos ADD COLUMN in_show INTEGER NOT NULL DEFAULT 1;
    ALTER TABLE photos ADD COLUMN crop_mode TEXT NOT NULL DEFAULT 'fill';
    ALTER TABLE photos ADD COLUMN crop_x INTEGER NOT NULL DEFAULT 50;
    ALTER TABLE photos ADD COLUMN crop_y INTEGER NOT NULL DEFAULT 50;
    ALTER TABLE photos ADD COLUMN crop_zoom INTEGER NOT NULL DEFAULT 100;
    """,
    """
    ALTER TABLE photos ADD COLUMN frame_sha256 TEXT NOT NULL DEFAULT '';
    """,
    """
    ALTER TABLE frame ADD COLUMN current_since TEXT;
    """,
]


def connect(db_file: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(db_file)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(db_file: Path) -> None:
    db_file.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(db_file)) as connection:
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        if version > len(MIGRATIONS):
            raise RuntimeError(f"Baza ma wersję {version}, a program zna {len(MIGRATIONS)}.")

        for number, sql in enumerate(MIGRATIONS[version:], start=version + 1):
            connection.executescript(f"BEGIN; {sql} PRAGMA user_version = {number}; COMMIT;")

        with connection:
            connection.execute(
                "INSERT OR IGNORE INTO frame (id, page_key, frame_token) VALUES (1, ?, ?)",
                (secrets.token_urlsafe(32), secrets.token_urlsafe(32)),
            )


def add_photo(
    db_file: Path, name: str, original_file: str, added_at: str, frame_sha256: str
) -> int:
    with closing(connect(db_file)) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO photos (name, original_file, added_at, frame_sha256)"
            " VALUES (?, ?, ?, ?)",
            (name, original_file, added_at, frame_sha256),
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


def get_frame(db_file: Path) -> sqlite3.Row:
    with closing(connect(db_file)) as connection:
        return connection.execute("SELECT * FROM frame").fetchone()


def update_photo(db_file: Path, photo_id: int, **values) -> None:
    columns = ", ".join(f"{column} = ?" for column in values)
    with closing(connect(db_file)) as connection, connection:
        connection.execute(
            f"UPDATE photos SET {columns} WHERE id = ?", (*values.values(), photo_id)
        )


def update_frame(db_file: Path, **values) -> None:
    columns = ", ".join(f"{column} = ?" for column in values)
    with closing(connect(db_file)) as connection, connection:
        connection.execute(f"UPDATE frame SET {columns}", tuple(values.values()))


def show_photo(db_file: Path, photo_id: int) -> None:
    with closing(connect(db_file)) as connection, connection:
        connection.execute(
            "UPDATE frame SET show_photo_id = ?, show_nr = show_nr + 1", (photo_id,)
        )

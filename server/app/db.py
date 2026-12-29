import secrets
import sqlite3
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
    """
    ALTER TABLE frame ADD COLUMN brightness INTEGER NOT NULL DEFAULT 100;
    """,
]


# otwiera bazę, do kolumn można sięgać po nazwie
def connect(db_file: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(db_file)
    connection.row_factory = sqlite3.Row
    return connection


def read_all(db_file: Path, sql: str, values: tuple = ()) -> list[sqlite3.Row]:
    connection = connect(db_file)
    rows = connection.execute(sql, values).fetchall()
    connection.close()
    return rows


def read_one(db_file: Path, sql: str, values: tuple = ()) -> sqlite3.Row | None:
    rows = read_all(db_file, sql, values)
    if len(rows) == 0:
        return None
    return rows[0]


def write(db_file: Path, sql: str, values: tuple = ()) -> int:
    connection = connect(db_file)
    try:
        cursor = connection.execute(sql, values)
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


# przy starcie serwera tworzy bazę, a za pierwszym razem też klucz i token
def init_db(db_file: Path) -> None:
    db_file.parent.mkdir(parents=True, exist_ok=True)
    connection = connect(db_file)
    try:
        update_tables(connection)
    finally:
        connection.close()

    if get_frame(db_file) is None:
        page_key = secrets.token_urlsafe(32)
        frame_token = secrets.token_urlsafe(32)
        write(
            db_file,
            "INSERT INTO frame (id, page_key, frame_token) VALUES (1, ?, ?)",
            (page_key, frame_token),
        )


# dodaje do bazy brakujące tabele i kolumny
def update_tables(connection: sqlite3.Connection) -> None:
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    if version > len(MIGRATIONS):
        raise RuntimeError(f"Baza ma wersję {version}, a program zna {len(MIGRATIONS)}.")

    while version < len(MIGRATIONS):
        sql = MIGRATIONS[version]
        version += 1
        connection.executescript(f"BEGIN; {sql} PRAGMA user_version = {version}; COMMIT;")


# dodaje zdjęcie i od razu każe ramce je pokazać, zapisuje się oba albo nic
def add_photo(
    db_file: Path, name: str, original_file: str, added_at: str, frame_sha256: str
) -> int:
    connection = connect(db_file)
    try:
        cursor = connection.execute(
            "INSERT INTO photos (name, original_file, added_at, frame_sha256) VALUES (?, ?, ?, ?)",
            (name, original_file, added_at, frame_sha256),
        )
        photo_id = cursor.lastrowid
        connection.execute(
            "UPDATE frame SET show_photo_id = ?, show_nr = show_nr + 1", (photo_id,)
        )
        connection.commit()
        return photo_id
    finally:
        connection.close()


def list_photos(db_file: Path) -> list[sqlite3.Row]:
    return read_all(db_file, "SELECT * FROM photos ORDER BY id DESC")


def get_photo(db_file: Path, photo_id: int) -> sqlite3.Row | None:
    return read_one(db_file, "SELECT * FROM photos WHERE id = ?", (photo_id,))


def delete_photo(db_file: Path, photo_id: int) -> None:
    write(db_file, "DELETE FROM photos WHERE id = ?", (photo_id,))


def get_frame(db_file: Path) -> sqlite3.Row | None:
    return read_one(db_file, "SELECT * FROM frame")


def update_photo(db_file: Path, photo_id: int, changes: dict) -> None:
    # changes: nazwa kolumny i nowa wartość, np. {"in_show": True}
    for column, value in changes.items():
        write(db_file, f"UPDATE photos SET {column} = ? WHERE id = ?", (value, photo_id))


def update_frame(db_file: Path, changes: dict) -> None:
    for column, value in changes.items():
        write(db_file, f"UPDATE frame SET {column} = ?", (value,))


# większy numer mówi ramce, że ma zmienić zdjęcie
def show_photo(db_file: Path, photo_id: int) -> None:
    write(db_file, "UPDATE frame SET show_photo_id = ?, show_nr = show_nr + 1", (photo_id,))

from contextlib import closing

import pytest

from app.db import MIGRATIONS, connect, get_frame, init_db, list_photos


def test_second_start_keeps_data(tmp_path):
    db_file = tmp_path / "data" / "test.db"
    init_db(db_file)
    with closing(connect(db_file)) as connection, connection:
        connection.execute(
            "INSERT INTO photos (name, original_file, added_at) VALUES ('Kot', 'a.jpg', '2026')"
        )

    init_db(db_file)

    with closing(connect(db_file)) as connection:
        assert connection.execute("SELECT name FROM photos").fetchone()["name"] == "Kot"


def test_unknown_version_is_rejected(tmp_path):
    db_file = tmp_path / "test.db"
    with closing(connect(db_file)) as connection:
        connection.execute("PRAGMA user_version = 99")

    with pytest.raises(RuntimeError, match="99"):
        init_db(db_file)


def test_old_database_is_upgraded_without_losing_photos(tmp_path):
    db_file = tmp_path / "test.db"
    with closing(connect(db_file)) as connection:
        connection.executescript(f"{MIGRATIONS[0]} PRAGMA user_version = 1;")
        connection.execute(
            "INSERT INTO photos (name, original_file, added_at) VALUES ('Kot', 'a.jpg', '2026')"
        )
        connection.commit()

    init_db(db_file)

    assert list_photos(db_file)[0]["name"] == "Kot"
    assert get_frame(db_file)["name"] == "Moja ramka"


def test_keys_do_not_change_after_restart(tmp_path):
    db_file = tmp_path / "test.db"
    init_db(db_file)
    first = get_frame(db_file)["page_key"]

    init_db(db_file)

    assert get_frame(db_file)["page_key"] == first
    assert len(first) >= 43

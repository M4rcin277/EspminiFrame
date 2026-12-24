from contextlib import closing

import pytest

from app.db import connect, init_db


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

from app import db
from app.models import Photo


def test_second_start_keeps_photos_and_keys(tmp_path):
    db_file = tmp_path / "data" / "test.db"
    db.init_db(db_file)
    db.add_photo(Photo(name="Kot", original_file="a.jpg", added_at="2026"))
    first_key = db.get_frame().page_key

    db.init_db(db_file)

    assert db.list_photos()[0].name == "Kot"
    assert db.get_frame().page_key == first_key
    assert len(first_key) >= 43


def test_new_database_has_default_settings(tmp_path):
    db.init_db(tmp_path / "test.db")

    frame = db.get_frame()

    assert frame.name == "Moja ramka"
    assert frame.interval_s == 30
    assert frame.brightness == 100

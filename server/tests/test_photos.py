import io
import sqlite3
from contextlib import closing

import pytest
from PIL import Image
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.main import create_app


def upload(client, page, content, name="Kot.jpg"):
    return client.post(f"{page}/api/photos", files={"file": (name, content)})


def saved_files(settings):
    return list(settings.originals_dir.iterdir())


def test_photo_is_saved_unchanged_under_random_name(client, page, settings, make_image):
    content = make_image()

    response = upload(client, page, content)

    assert response.status_code == 201
    [file] = saved_files(settings)
    assert file.read_bytes() == content
    assert "Kot" not in file.name


def test_text_pretending_to_be_photo_is_rejected(client, page, settings):
    response = upload(client, page, b"to nie jest zdjecie")

    assert response.status_code == 415
    assert response.json()["error"] == "unreadable"
    assert saved_files(settings) == []


def test_damaged_photo_is_rejected(client, page, settings, make_image):
    content = make_image()

    response = upload(client, page, content[: len(content) // 2])

    assert response.status_code == 415
    assert saved_files(settings) == []


def test_too_big_file_is_rejected(client, page, settings):
    response = upload(client, page, b"x" * (settings.max_file_bytes + 1))

    assert response.status_code == 413
    assert response.json()["message"] == "Plik jest za duży. Limit to 1 MB."


def test_too_many_pixels_are_rejected(client, page, make_image):
    response = upload(client, page, make_image(1001, 1000))

    assert response.status_code == 413
    assert response.json()["error"] == "too_many_pixels"


def test_list_shows_newest_first(client, page, make_image):
    assert client.get(f"{page}/api/state").json()["photos"] == []
    upload(client, page, make_image(), "Kot.jpg")
    upload(client, page, make_image(), "Jezioro.jpg")

    photos = client.get(f"{page}/api/state").json()["photos"]

    assert [photo["name"] for photo in photos] == ["Jezioro", "Kot"]


def test_deleted_photo_leaves_list_and_disk(client, page, settings, make_image):
    photo_id = upload(client, page, make_image()).json()["id"]

    assert client.delete(f"{page}/api/photos/{photo_id}").status_code == 204

    assert client.get(f"{page}/api/state").json()["photos"] == []
    assert saved_files(settings) == []
    assert list(settings.previews_dir.iterdir()) == []


def test_deleting_missing_photo_gives_404(client, page):
    response = client.delete(f"{page}/api/photos/999")

    assert response.status_code == 404
    assert response.json()["error"] == "not_found"


def test_preview_is_small_jpeg(client, page, make_image):
    photo_id = upload(client, page, make_image(900, 900, format="PNG"), "Kot.png").json()["id"]

    response = client.get(f"{page}/api/photos/{photo_id}/preview")

    assert response.headers["content-type"] == "image/jpeg"
    assert Image.open(io.BytesIO(response.content)).size == (640, 480)


def test_photo_can_leave_the_show(client, page, make_image):
    photo_id = upload(client, page, make_image()).json()["id"]

    client.patch(f"{page}/api/photos/{photo_id}", json={"in_show": False})

    assert client.get(f"{page}/api/state").json()["photos"][0]["in_show"] is False


def test_saved_crop_looks_like_tried_crop(client, page, make_image):
    photo_id = upload(client, page, make_image(900, 300)).json()["id"]
    before = client.get(f"{page}/api/photos/{photo_id}/preview").content
    crop = {"mode": "whole", "x": 50, "y": 50, "zoom": 100}

    tried = client.get(f"{page}/api/photos/{photo_id}/try-crop", params=crop).content
    assert client.get(f"{page}/api/photos/{photo_id}/preview").content == before

    assert client.patch(f"{page}/api/photos/{photo_id}", json={"crop": crop}).status_code == 204
    assert client.get(f"{page}/api/photos/{photo_id}/preview").content == tried
    assert client.get(f"{page}/api/state").json()["photos"][0]["crop"] == crop


def test_wrong_crop_is_rejected(client, page, make_image):
    photo_id = upload(client, page, make_image()).json()["id"]

    response = client.patch(f"{page}/api/photos/{photo_id}", json={"crop": {"zoom": 999}})

    assert response.status_code == 422


def test_unfinished_photo_is_completed_after_restart(client, page, settings, make_image):
    photo_id = upload(client, page, make_image()).json()["id"]
    [frame_file] = settings.frame_files_dir.iterdir()
    frame_file.unlink()
    db.update_photo(photo_id, {"frame_sha256": ""})

    create_app(settings)

    assert frame_file.stat().st_size == 153_600
    assert db.get_photo(photo_id).frame_sha256


def test_failed_save_leaves_no_photo(client, page, settings, make_image):
    # psuje drugi zapis: baza nie pozwala zmienić tabeli frame
    with closing(sqlite3.connect(settings.db_file)) as connection:
        connection.execute(
            "CREATE TRIGGER broken BEFORE UPDATE ON frame BEGIN SELECT RAISE(ABORT, 'test'); END"
        )

    with pytest.raises(SQLAlchemyError):
        upload(client, page, make_image())

    assert db.list_photos() == []
    assert saved_files(settings) == []

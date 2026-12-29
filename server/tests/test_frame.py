import hashlib
from datetime import datetime, timedelta, timezone

import pytest

from app import db


@pytest.fixture
def headers(client, settings):
    return {"Authorization": f"Bearer {db.get_frame(settings.db_file)['frame_token']}"}


@pytest.fixture
def add(client, page, make_image):
    def add_photo(color="red"):
        files = {"file": ("Kot.jpg", make_image(color=color))}
        return client.post(f"{page}/api/photos", files=files).json()["id"]

    return add_photo


def sync(client, headers, photo_id=None):
    return client.post("/frame/sync", json={"photo_id": photo_id}, headers=headers).json()


def frame(client, page):
    return client.get(f"{page}/api/state").json()["frame"]


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer zly"}])
def test_frame_needs_token(client, page, headers):
    assert client.post("/frame/sync", json={}, headers=headers).status_code == 401
    assert client.get("/frame/photos/1", headers=headers).status_code == 401


def test_downloaded_file_matches_the_list(client, page, headers, add):
    photo_id = add()

    [photo] = sync(client, headers)["photos"]
    content = client.get(f"/frame/photos/{photo_id}", headers=headers).content

    assert len(content) == 153_600
    assert hashlib.sha256(content).hexdigest() == photo["sha256"]


def test_changed_crop_changes_the_sum(client, page, headers, make_image):
    client.post(f"{page}/api/photos", files={"file": ("a.jpg", make_image(900, 300))})
    [before] = sync(client, headers)["photos"]

    client.patch(f"{page}/api/photos/{before['id']}", json={"crop": {"mode": "whole"}})

    [after] = sync(client, headers)["photos"]
    assert after["sha256"] != before["sha256"]


def test_page_knows_what_frame_shows(client, page, headers, add):
    photo_id = add()
    assert frame(client, page)["online"] is False

    sync(client, headers, photo_id)

    assert frame(client, page)["online"] is True
    assert frame(client, page)["current_photo_id"] == photo_id


def test_silent_frame_is_offline(client, page, settings, headers):
    sync(client, headers)
    db.update_frame(settings.db_file, {"last_seen": "2020-01-01T00:00:00+00:00"})

    assert frame(client, page)["online"] is False


def test_new_photo_is_shown_at_once(client, page, headers, add):
    before = sync(client, headers)["show"]["nr"]

    photo_id = add()

    assert sync(client, headers)["show"] == {"nr": before + 1, "photo_id": photo_id}


def test_next_and_previous_skip_photos_out_of_show(client, page, headers, add):
    oldest, hidden, newest = add(), add(), add()
    client.patch(f"{page}/api/photos/{hidden}", json={"in_show": False})

    sync(client, headers, newest)
    client.post(f"{page}/api/show", json={"action": "next"})
    assert sync(client, headers, oldest)["show"]["photo_id"] == oldest

    client.post(f"{page}/api/show", json={"action": "prev"})
    assert sync(client, headers, newest)["show"]["photo_id"] == newest


def test_empty_show_gives_clear_message(client, page):
    response = client.post(f"{page}/api/show", json={"action": "next"})

    assert response.status_code == 409
    assert response.json()["message"] == "W pokazie nie ma żadnego zdjęcia."


def test_pause_and_missing_photo(client, page, headers):
    client.post(f"{page}/api/show", json={"action": "pause"})
    assert sync(client, headers)["playing"] is False

    assert client.post(f"{page}/api/show", json={"action": "photo", "id": 99}).status_code == 404
    assert client.post(f"{page}/api/show", json={"action": "photo"}).status_code == 404


def test_shown_time_counts_from_photo_change(client, page, settings, headers, add):
    first, second = add(), add()
    assert frame(client, page)["shown_for_s"] is None

    sync(client, headers, first)
    minute_ago = datetime.now(timezone.utc) - timedelta(seconds=60)
    db.update_frame(settings.db_file, {"current_since": minute_ago.isoformat()})
    sync(client, headers, first)
    assert 60 <= frame(client, page)["shown_for_s"] < 70

    sync(client, headers, second)
    assert frame(client, page)["shown_for_s"] < 10


def test_brightness_reaches_the_frame(client, page, headers):
    assert sync(client, headers)["brightness"] == 100

    client.patch(f"{page}/api/settings", json={"brightness": 40})

    assert sync(client, headers)["brightness"] == 40
    assert frame(client, page)["brightness"] == 40

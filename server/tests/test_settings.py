import pytest


def frame(client, page):
    return client.get(f"{page}/api/state").json()["frame"]


def test_settings_are_saved(client, page):
    response = client.patch(f"{page}/api/settings", json={"name": " Salon ", "interval_s": 60})

    assert response.status_code == 204
    assert frame(client, page)["name"] == "Salon"
    assert frame(client, page)["interval_s"] == 60
    assert frame(client, page)["order_mode"] == "newest"


@pytest.mark.parametrize("change", [{"name": "  "}, {"name": None}, {"interval_s": 7}, {"brightness": 5}])
def test_wrong_settings_are_rejected(client, page, change):
    response = client.patch(f"{page}/api/settings", json=change)

    assert response.status_code == 422
    assert response.json()["message"] == "Nieprawidłowe dane."
    assert frame(client, page)["name"] == "Moja ramka"


def test_page_does_not_get_secrets(client, page):
    assert not {"page_key", "frame_token"} & frame(client, page).keys()

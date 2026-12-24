import pytest


def frame(client):
    return client.get("/api/state").json()["frame"]


def test_settings_are_saved(client):
    response = client.patch("/api/settings", json={"name": " Salon ", "interval_s": 60})

    assert response.status_code == 204
    assert frame(client)["name"] == "Salon"
    assert frame(client)["interval_s"] == 60
    assert frame(client)["order_mode"] == "newest"


@pytest.mark.parametrize("change", [{"name": "  "}, {"name": None}, {"interval_s": 7}])
def test_wrong_settings_are_rejected(client, change):
    response = client.patch("/api/settings", json=change)

    assert response.status_code == 422
    assert response.json()["message"] == "Nieprawidłowe dane."
    assert frame(client)["name"] == "Moja ramka"


def test_page_does_not_get_secrets(client):
    assert not {"page_key", "frame_token"} & frame(client).keys()

import pytest


def test_page_and_its_files_are_served(client, page):
    response = client.get(f"{page}/")

    assert response.status_code == 200
    assert "Moja ramka" in response.text
    assert response.headers["referrer-policy"] == "no-referrer"
    assert client.get("/css/base.css").headers["content-type"].startswith("text/css")
    assert client.get("/js/app.js").headers["content-type"].startswith("text/javascript")


@pytest.mark.parametrize("path", ["/", "/README.md", "/r/zly-klucz/", "/r/ż/api/state"])
def test_everything_else_is_404(client, path):
    assert client.get(path).status_code == 404


def test_wrong_key_cannot_change_anything(client, page):
    assert client.patch("/r/zly/api/settings", json={"name": "Haker"}).status_code == 404
    assert client.post("/r/zly/api/new-link").status_code == 404
    assert client.get(f"{page}/api/state").json()["frame"]["name"] == "Moja ramka"


def test_new_link_disables_the_old_one(client, page):
    key = client.post(f"{page}/api/new-link").json()["key"]

    assert client.get(f"{page}/").status_code == 404
    assert client.get(f"/r/{key}/").status_code == 200


def test_huge_request_is_stopped_before_reading(client):
    response = client.post("/r/zly/api/photos", content=b"x" * 2_000_000)

    assert response.status_code == 413
    assert response.json()["message"] == "Plik jest za duży. Limit to 1 MB."


def test_request_without_size_is_stopped(client):
    assert client.post("/r/zly/api/photos", content=iter([b"x"])).status_code == 411

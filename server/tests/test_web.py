from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app.main import create_app, print_links


def test_page_and_its_files_are_served(client, page):
    response = client.get(f"{page}/")

    assert response.status_code == 200
    assert "Moja ramka" in response.text
    assert response.headers["referrer-policy"] == "no-referrer"
    assert client.get("/css/base.css").headers["content-type"].startswith("text/css")
    assert client.get("/js/app.js").headers["content-type"].startswith("text/javascript")


@pytest.mark.parametrize("path", ["/", "/README.md", "/page/zly-klucz/", "/page/ż/api/state"])
def test_everything_else_is_404(client, path):
    assert client.get(path).status_code == 404


def test_wrong_key_cannot_change_anything(client, page):
    assert client.patch("/page/zly/api/settings", json={"name": "Haker"}).status_code == 404
    assert client.post("/page/zly/api/new-link").status_code == 404
    assert client.get(f"{page}/api/state").json()["frame"]["name"] == "Moja ramka"


def test_new_link_disables_the_old_one(client, page):
    key = client.post(f"{page}/api/new-link").json()["key"]

    assert client.get(f"{page}/").status_code == 404
    assert client.get(f"/page/{key}/").status_code == 200


def test_huge_request_is_stopped_before_reading(client):
    response = client.post("/page/zly/api/photos", content=b"x" * 2_000_000)

    assert response.status_code == 413
    assert response.json()["message"] == "Plik jest za duży. Limit to 1 MB."


def test_request_without_size_is_stopped(client):
    assert client.post("/page/zly/api/photos", content=iter([b"x"])).status_code == 411


@pytest.mark.parametrize(
    "computer, address, status",
    [
        ("127.0.0.1", "http://localhost:8000", 200),
        ("192.168.0.20", "http://192.168.0.105:8000", 404),
        ("192.168.0.20", "http://localhost:8000", 404),
        ("127.0.0.1", "http://obca-strona.pl:8000", 404),
    ],
)
def test_only_this_computer_enters_without_key(settings, computer, address, status):
    client = TestClient(create_app(settings), base_url=address, client=(computer, 5000))

    assert client.get("/").status_code == status


def test_printed_phone_link_opens_the_page(client, settings, capsys):
    print_links(replace(settings, host="0.0.0.0"))

    [line] = [line for line in capsys.readouterr().out.splitlines() if "telefonie" in line]
    path = line.split(":8000")[1]
    assert client.get(path).status_code == 200


def test_copied_link_opens_the_page(client, page):
    link = client.get(f"{page}/api/link").json()["link"]

    assert link == f"http://localhost:8000{page}/"
    assert client.get(link).status_code == 200


@pytest.mark.parametrize("path", ["/", "/css/base.css", "/js/app.js"])
def test_browser_checks_for_new_files(client, page, path):
    if path == "/":
        path = f"{page}/"

    assert client.get(path).headers["cache-control"] == "no-cache"

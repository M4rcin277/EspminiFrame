def test_page_and_its_files_are_served(client):
    page = client.get("/")

    assert page.status_code == 200
    assert "Moja ramka" in page.text
    assert client.get("/css/base.css").headers["content-type"].startswith("text/css")
    assert client.get("/js/app.js").headers["content-type"].startswith("text/javascript")


def test_other_files_are_not_served(client):
    assert client.get("/README.md").status_code == 404

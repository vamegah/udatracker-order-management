from flask import url_for


def test_flask_root():
    from src.udatracker.api.flask_app import app

    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"

import json
from uuid import uuid4

import pytest

from app import app
from flower import PRESETS
from emotion import QUESTIONS


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "TESTING", True)
    monkeypatch.setitem(app.config, "GARDEN_FILE", tmp_path / "garden.json")
    return app.test_client()


def test_empty_garden_then_save_and_reload(client):
    assert "Your garden is ready to grow" in client.get("/garden").get_data(as_text=True)
    session_id = str(uuid4())
    response = client.post("/garden/plant", data={"session_id": session_id, "technique": "box"})
    assert response.status_code == 200
    html = client.get("/garden").get_data(as_text=True)
    assert "Box breathing" in html
    assert PRESETS["box"]["color"] in html
    assert "<svg" in html


def test_session_page_offers_save_without_waiting(client):
    answers = {f"q{i}": "3" for i in range(len(QUESTIONS))}
    answers.update({"safety": "1", "stress": "6"})
    html = client.post("/result", data=answers).get_data(as_text=True)
    assert 'id="save-flower"' in html
    assert "Save now, or finish the session" in html
    assert "Visit my garden" in html


def test_retry_does_not_add_a_duplicate(client):
    data = {"session_id": str(uuid4()), "technique": "box"}
    assert client.post("/garden/plant", data=data).status_code == 200
    assert client.post("/garden/plant", data=data).status_code == 200
    assert len(json.loads(app.config["GARDEN_FILE"].read_text())) == 1


def test_different_completed_sessions_add_separate_flowers(client):
    for technique in ("box", "even"):
        assert client.post("/garden/plant", data={"session_id": str(uuid4()), "technique": technique}).status_code == 200
    html = client.get("/garden").get_data(as_text=True)
    assert "Box breathing" in html and "Even breathing" in html


def test_invalid_data_does_not_write_to_garden(client):
    assert client.post("/garden/plant", data={"session_id": str(uuid4()), "technique": "unknown"}).status_code == 400
    assert client.post("/garden/plant", data={"session_id": "bad", "technique": "box"}).status_code == 400
    assert not app.config["GARDEN_FILE"].exists()


def test_invalid_existing_file_is_not_overwritten(client):
    path = app.config["GARDEN_FILE"]
    path.write_text("not json")
    assert client.get("/garden").status_code == 500
    assert client.post("/garden/plant", data={"session_id": str(uuid4()), "technique": "box"}).status_code != 200
    assert path.read_text() == "not json"

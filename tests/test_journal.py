"""Reflection storage and Flask flow, using temporary files only."""
import json
import re
from uuid import uuid4

import pytest

from app import app
from emotion import QUESTIONS
from journal import JournalEntry, JournalStore, MAX_JOURNAL_LENGTH
from flower import PRESETS


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "TESTING", True)
    monkeypatch.setitem(app.config, "JOURNAL_FILE", tmp_path / "journal.json")
    monkeypatch.setitem(app.config, "GARDEN_FILE", tmp_path / "garden.json")
    return app.test_client()


def reflection_data(**overrides):
    data = {"session_id": str(uuid4()), "technique": "box", "before": "7", "after": "4", "note": "I feel calmer.\nI took my time."}
    data.update(overrides)
    return data


def test_checkin_rating_flows_into_reflection_and_journal(client):
    answers = {f"q{i}": "3" for i in range(len(QUESTIONS))}
    answers.update({"safety": "1", "stress": "7"})
    result = client.post("/result", data=answers).get_data(as_text=True)
    assert 'name="before" value="7"' in result
    session_id = re.search(r'name="session_id" id="reflection-session-id" value="([^"]+)"', result).group(1)
    technique = re.search(r'name="technique" value="([^"]+)"', result).group(1)
    data = reflection_data(session_id=session_id, technique=technique)
    form = client.post("/reflection", data=data)
    assert form.status_code == 200
    assert "7 / 10" in form.get_data(as_text=True)
    saved = client.post("/reflection/save", data=data, follow_redirects=True)
    html = saved.get_data(as_text=True)
    assert saved.status_code == 200
    assert "Your reflection has been saved" in html
    assert "7 / 10" in html and "4 / 10" in html
    assert "I feel calmer." in html
    # A later request loads the same entry from disk.
    assert "I took my time." in client.get("/journal").get_data(as_text=True)


def test_multiple_sessions_and_optional_note_are_saved(client):
    assert "Your journal is ready" in client.get("/journal").get_data(as_text=True)
    for note in ("First note", ""):
        assert client.post("/reflection/save", data=reflection_data(note=note)).status_code == 302
    html = client.get("/journal").get_data(as_text=True)
    assert "First note" in html and "No note added." in html


def test_each_reflection_has_its_techniques_flower(client):
    client.post("/reflection/save", data=reflection_data(technique="box", note="Box entry"))
    client.post("/reflection/save", data=reflection_data(technique="even", note="Even entry"))
    html = client.get("/journal").get_data(as_text=True)
    articles = re.findall(r'<article class="card journal-entry">(.*?)</article>', html, re.S)
    assert len(articles) == 2
    assert "Even entry" in articles[0] and PRESETS["even"]["color"] in articles[0]
    assert "Box entry" in articles[1] and PRESETS["box"]["color"] in articles[1]
    assert all("<svg" in article for article in articles)


def test_retry_updates_same_session_without_duplicate(client):
    data = reflection_data()
    assert client.post("/reflection/save", data=data).status_code == 302
    data.update(after="3", note="Updated")
    assert client.post("/reflection/save", data=data).status_code == 302
    entries = json.loads(app.config["JOURNAL_FILE"].read_text())
    assert len(entries) == 1
    assert entries[0]["after"] == 3 and entries[0]["note"] == "Updated"


@pytest.mark.parametrize("overrides", [
    {"before": "0"}, {"after": "11"}, {"after": ""}, {"after": "2.5"},
    {"session_id": "invalid"}, {"technique": "unknown"}, {"note": "x" * (MAX_JOURNAL_LENGTH + 1)},
])
def test_invalid_reflections_are_not_saved_and_text_is_kept(client, overrides):
    data = reflection_data(**overrides)
    response = client.post("/reflection/save", data=data)
    assert response.status_code == 400
    assert not app.config["JOURNAL_FILE"].exists()
    assert data["note"][:20] in response.get_data(as_text=True)


def test_journal_note_is_escaped(client):
    client.post("/reflection/save", data=reflection_data(note="<script>alert(1)</script>"))
    html = client.get("/journal").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_damaged_journal_is_not_overwritten(client):
    path = app.config["JOURNAL_FILE"]
    path.write_text("not json")
    assert client.get("/journal").status_code == 500
    response = client.post("/reflection/save", data=reflection_data())
    assert response.status_code == 500
    assert "I feel calmer." in response.get_data(as_text=True)
    assert path.read_text() == "not json"


def test_store_rejects_invalid_ratings(tmp_path):
    with pytest.raises(ValueError):
        JournalEntry(str(uuid4()), "box", True, 4)
    store = JournalStore(tmp_path / "journal.json")
    assert store.load() == []

"""Tests for app.py (the Flask routes). Run from the bloom/ folder with:  pytest tests/test_app.py

Flask's test client sends fake requests to the app without opening a browser.
"""
from html import unescape

import pytest

from app import app, analyzer, planner
from emotion import QUESTIONS
from breathing import TECHNIQUES


def good_form(**overrides):
    """A complete, valid form: every question answered 3, safety answer 1, stress 6."""
    form = {f"q{i}": "3" for i in range(len(QUESTIONS))}
    form.update({"safety": "1", "stress": "6"})
    form.update(overrides)
    return form


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


# --- the check-in page --------------------------------------------------------
def test_check_in_page_shows_every_question(client):
    response = client.get("/form")
    html = unescape(response.get_data(as_text=True))   # turns &#39; back into '
    assert response.status_code == 200
    for question in QUESTIONS:
        assert question["text"] in html


# --- the result page ----------------------------------------------------------
def test_result_page_shows_flower_and_plan(client):
    response = client.post("/result", data=good_form())
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "<svg" in html
    assert any(entry["label"] in html for entry in TECHNIQUES.values())


def test_result_page_shows_what_the_planner_chose(client):
    answers = {f"q{i}": "1" for i in range(len(QUESTIONS))}
    answers["q0"], answers["q1"] = "5", "5"             # worry-heavy day
    response = client.post("/result", data=good_form(**answers))
    profile = analyzer.analyze([int(answers[f"q{i}"]) for i in range(len(QUESTIONS))])
    expected_label = planner.make_plan(profile, 6)["label"]
    assert expected_label in response.get_data(as_text=True)


def test_result_page_has_animated_flower_and_begin_button(client):
    html = client.post("/result", data=good_form()).get_data(as_text=True)
    assert "animateTransform" in html
    assert 'id="begin"' in html


def test_all_not_at_all_shows_no_signal_message(client):
    answers = {f"q{i}": "1" for i in range(len(QUESTIONS))}
    response = client.post("/result", data=good_form(**answers))
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "no stress signal" in html


# --- the safety rule ----------------------------------------------------------
def test_high_safety_answer_shows_crisis_page_not_a_plan(client):
    response = client.post("/result", data=good_form(safety="5"))
    html = response.get_data(as_text=True)
    assert "988" in html
    assert "<svg" not in html
    assert not any(entry["label"] in html for entry in TECHNIQUES.values())


def test_safety_is_checked_even_if_other_fields_are_missing(client):
    response = client.post("/result", data={"safety": "4"})
    assert response.status_code == 200
    assert "988" in response.get_data(as_text=True)


# --- bad input ------------------------------------------------------------------
def test_missing_answer_returns_error(client):
    form = good_form()
    del form["q0"]
    response = client.post("/result", data=form)
    assert response.status_code == 400
    assert "answer every question" in response.get_data(as_text=True)


@pytest.mark.parametrize("bad_value", ["abc", "9", "0", "2.5"])
def test_invalid_question_answer_returns_error(client, bad_value):
    response = client.post("/result", data=good_form(q0=bad_value))
    assert response.status_code == 400


@pytest.mark.parametrize("bad_stress", ["0", "11", "x"])
def test_invalid_stress_returns_error(client, bad_stress):
    response = client.post("/result", data=good_form(stress=bad_stress))
    assert response.status_code == 400


def test_result_page_rejects_get(client):
    assert client.get("/result").status_code == 405

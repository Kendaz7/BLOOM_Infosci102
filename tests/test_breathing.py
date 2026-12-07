"""Tests for breathing.py. Run from the bloom/ folder with:  pytest tests/test_breathing.py

Written BEFORE the code (test-first). Most fail until you implement the matching
piece; each one turning green is a milestone.
"""
import pytest

from breathing import (
    TECHNIQUES, DEFAULT_TECHNIQUE, MIN_BREATHS, MAX_BREATHS,
    BreathingPattern, BreathingPlanner, get_technique,
)
from emotion import CATEGORIES
from flower import PRESETS


def profile_of(**scores):
    """Build a full emotion profile; categories not mentioned get 0."""
    return {category: scores.get(category, 0.0) for category in CATEGORIES}


@pytest.fixture
def planner():
    return BreathingPlanner()


# --- get_technique (already implemented) ------------------------------------
def test_get_technique_unknown_raises():
    with pytest.raises(ValueError):
        get_technique("nope")


# --- the data table ----------------------------------------------------------
def test_technique_keys_match_flower_presets():
    assert set(TECHNIQUES) == set(PRESETS)


def test_every_technique_has_valid_timings_and_suits():
    for name, entry in TECHNIQUES.items():
        BreathingPattern(*entry["timings"])          # should not raise
        assert set(entry["suits"]) == set(CATEGORIES), name


# --- STEP 1: BreathingPattern ------------------------------------------------
def test_cycle_seconds_box():
    assert BreathingPattern(4, 4, 4, 4).cycle_seconds == 16


def test_cycle_seconds_four_seven_eight():
    assert BreathingPattern(4, 7, 8, 0).cycle_seconds == 19


def test_pattern_accepts_floats():
    assert BreathingPattern(4.5, 0, 6, 0).cycle_seconds == pytest.approx(10.5)


def test_pattern_stores_values():
    pattern = BreathingPattern(4, 7, 8, 1)
    assert (pattern.inhale, pattern.hold_in, pattern.exhale, pattern.hold_out) == (4, 7, 8, 1)


@pytest.mark.parametrize("bad_args", [
    (0, 0, 4, 0),        # no inhale
    (4, 0, 0, 0),        # no exhale
    (-1, 0, 4, 0),       # negative inhale
    (4, -1, 4, 0),       # negative hold
    ("4", 0, 4, 0),      # not a number
    (True, 0, 4, 0),     # bool is not a real number here
    (4, 0, 4, None),     # missing value
])
def test_pattern_invalid_raises(bad_args):
    with pytest.raises(ValueError):
        BreathingPattern(*bad_args)


# --- STEP 2: BreathingPlanner setup + score ---------------------------------
def test_unknown_category_in_suits_raises():
    bad_table = {"x": {"label": "X", "timings": (4, 0, 4, 0), "suits": {"anxous": 1.0}}}  # typo on purpose
    with pytest.raises(ValueError):
        BreathingPlanner(techniques=bad_table)


def test_score_by_hand(planner):
    # 0.7 * 1.0 (anxious in 4-7-8) + 0.3 * 0.4 (restless in 4-7-8) = 0.82
    profile = profile_of(anxious=0.7, restless=0.3)
    assert planner.score(profile, "four_seven_eight") == pytest.approx(0.82)


def test_score_missing_category_raises(planner):
    with pytest.raises(ValueError):
        planner.score({"anxious": 1.0}, "box")


def test_score_unknown_technique_raises(planner):
    with pytest.raises(ValueError):
        planner.score(profile_of(anxious=1.0), "nope")


# --- STEP 3: rank and choose -------------------------------------------------
def test_rank_is_sorted_best_first(planner):
    ranking = planner.rank(profile_of(anxious=0.6, restless=0.4))
    scores = [score for _, score in ranking]
    assert scores == sorted(scores, reverse=True)
    assert len(ranking) == len(TECHNIQUES)


@pytest.mark.parametrize("emotion, expected", [
    ("anxious", "four_seven_eight"),
    ("overwhelmed", "box"),
    ("angry", "extended_exhale"),
    ("low", "even"),
    ("restless", "coherent"),
])
def test_choose_matches_dominant_emotion(planner, emotion, expected):
    assert planner.choose(profile_of(**{emotion: 1.0})) == expected


def test_choose_all_zero_profile_gives_default(planner):
    assert planner.choose(profile_of()) == DEFAULT_TECHNIQUE


# --- STEP 4: breath_count and make_plan ---------------------------------------
@pytest.mark.parametrize("stress", range(1, 11))
def test_breath_count_within_bounds(planner, stress):
    count = planner.breath_count(stress)
    assert isinstance(count, int)
    assert MIN_BREATHS <= count <= MAX_BREATHS


def test_breath_count_never_decreases_with_stress(planner):
    counts = [planner.breath_count(s) for s in range(1, 11)]
    assert counts == sorted(counts)


@pytest.mark.parametrize("bad_stress", [0, 11, -1, 5.5, "5", True])
def test_breath_count_invalid_raises(planner, bad_stress):
    with pytest.raises(ValueError):
        planner.breath_count(bad_stress)


def test_make_plan_has_expected_parts(planner):
    plan = planner.make_plan(profile_of(angry=1.0), stress_level=6)
    assert plan["technique"] == "extended_exhale"
    assert plan["label"] == TECHNIQUES["extended_exhale"]["label"]
    assert isinstance(plan["pattern"], BreathingPattern)
    assert plan["pattern"].cycle_seconds == 10
    assert MIN_BREATHS <= plan["breaths"] <= MAX_BREATHS

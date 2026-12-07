"""Tests for emotion.py. Run from the bloom/ folder with:  pytest"""
import pytest

from emotion import EmotionAnalyzer, QUESTIONS, SAFETY_THRESHOLD


@pytest.fixture
def analyzer():
    return EmotionAnalyzer()


def test_profile_sums_to_one(analyzer):
    profile = analyzer.analyze([4, 5, 3, 2, 1, 4, 2, 4])
    assert abs(sum(profile.values()) - 1) < 1e-9


def test_worry_heavy_answers_give_anxious_top(analyzer):
    # High on the two worry/racing-thought questions, "not at all" elsewhere.
    answers = [5, 5, 1, 1, 1, 1, 1, 1]
    profile = analyzer.analyze(answers)
    assert max(profile, key=profile.get) == "anxious"


def test_all_not_at_all_gives_zero_profile(analyzer):
    profile = analyzer.analyze([1] * len(QUESTIONS))
    assert all(score == 0.0 for score in profile.values())


def test_wrong_number_of_answers_raises(analyzer):
    with pytest.raises(ValueError):
        analyzer.analyze([3, 3, 3])


@pytest.mark.parametrize("bad_value", [0, 6, -1, "3", 3.5, True])
def test_invalid_answer_raises(analyzer, bad_value):
    answers = [3] * len(QUESTIONS)
    answers[0] = bad_value
    with pytest.raises(ValueError):
        analyzer.analyze(answers)


def test_unknown_category_in_weights_raises():
    bad_questions = [{"text": "x", "weights": {"anxous": 1.0}}]  # typo on purpose
    with pytest.raises(ValueError):
        EmotionAnalyzer(questions=bad_questions)


def test_safety_answer_at_threshold_is_flagged(analyzer):
    assert analyzer.is_safety_concern(SAFETY_THRESHOLD) is True


def test_safety_answer_below_threshold_is_not_flagged(analyzer):
    assert analyzer.is_safety_concern(1) is False


def test_invalid_safety_answer_raises(analyzer):
    with pytest.raises(ValueError):
        analyzer.is_safety_concern(7)

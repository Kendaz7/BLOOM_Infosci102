"""Check flower shapes, presets, and breathing animation."""
import pytest

from flower import (
    PRESETS, get_preset, petals_to_k, rose_points, points_to_path, build_flower_svg,
    breathing_animation,
)


# --- flower presets ---------------------------------------------------------
def test_get_preset_returns_known_technique():
    assert get_preset("box")["petals"] == 4


def test_get_preset_unknown_raises():
    with pytest.raises(ValueError):
        get_preset("not_a_technique")


# --- STEP 1: petals_to_k ---------------------------------------------------
@pytest.mark.parametrize("petals, expected_k", [(3, 3), (5, 5), (7, 7), (4, 2), (8, 4), (12, 6)])
def test_petals_to_k_valid(petals, expected_k):
    assert petals_to_k(petals) == expected_k


@pytest.mark.parametrize("bad_petals", [0, 1, 2, 6, 10, -4, 4.5, "5"])
def test_petals_to_k_invalid_raises(bad_petals):
    with pytest.raises(ValueError):
        petals_to_k(bad_petals)


def test_every_preset_has_a_valid_petal_count():
    for preset in PRESETS.values():
        petals_to_k(preset["petals"])   # should not raise


# --- STEP 2: rose_points ---------------------------------------------------
def test_rose_points_first_point_is_on_the_x_axis():
    # theta = 0 -> r = radius * cos(0) = radius, x = radius, y = 0
    x, y = rose_points(3, radius=50)[0]
    assert x == pytest.approx(50)
    assert y == pytest.approx(0)


def test_rose_points_stay_within_radius():
    for x, y in rose_points(5, radius=40):
        assert (x ** 2 + y ** 2) ** 0.5 <= 40 + 1e-9


@pytest.mark.parametrize("bad_k", [0, -1, 2.5])
def test_rose_points_invalid_k_raises(bad_k):
    with pytest.raises(ValueError):
        rose_points(bad_k)


def test_rose_points_invalid_radius_or_steps_raises():
    with pytest.raises(ValueError):
        rose_points(3, radius=0)
    with pytest.raises(ValueError):
        rose_points(3, steps=0)


# --- STEP 3: points_to_path ------------------------------------------------
def test_points_to_path_format():
    path = points_to_path([(0, 0), (1, 2), (3, 4)])
    assert path.startswith("M")
    assert path.endswith("Z")
    assert path.count("L") == 2


def test_points_to_path_too_few_points_raises():
    with pytest.raises(ValueError):
        points_to_path([(0, 0)])


# --- STEP 4: build_flower_svg ----------------------------------------------
def test_build_flower_svg_is_an_svg_with_a_path():
    svg = build_flower_svg("box")
    assert svg.strip().startswith("<svg")
    assert "<path" in svg


def test_build_flower_svg_uses_the_preset_color():
    assert PRESETS["box"]["color"] in build_flower_svg("box")


def test_build_flower_svg_unknown_technique_raises():
    with pytest.raises(ValueError):
        build_flower_svg("nope")


def test_every_preset_builds():
    for name in PRESETS:
        assert "<svg" in build_flower_svg(name)


# --- STEP 5: breathing_animation and the animated flower ----------------------
def test_breathing_animation_box_timings():
    tag = breathing_animation(4, 4, 4, 4, 5)
    assert 'dur="16s"' in tag
    assert 'repeatCount="5"' in tag
    assert 'keyTimes="0.0000; 0.2500; 0.5000; 0.7500; 1.0000"' in tag


def test_breathing_animation_skips_zero_holds():
    tag = breathing_animation(4, 0, 6, 0, 3)
    assert 'keyTimes="0.0000; 0.4000; 1.0000"' in tag
    assert tag.count("0.4 0 0.6 1") == 2        # one easing curve per segment


@pytest.mark.parametrize("bad_args", [
    (-1, 0, 4, 0, 3),     # negative timing
    (0, 0, 0, 0, 3),      # all zero
    ("4", 0, 4, 0, 3),    # not a number
    (4, 0, 4, 0, 0),      # no breaths
    (4, 0, 4, 0, 2.5),    # breaths not whole
    (4, 0, 4, 0, True),   # bool is not a real count
])
def test_breathing_animation_invalid_raises(bad_args):
    with pytest.raises(ValueError):
        breathing_animation(*bad_args)


def test_build_flower_svg_without_timings_is_still():
    assert "animateTransform" not in build_flower_svg("box")


def test_build_flower_svg_with_timings_is_animated():
    svg = build_flower_svg("box", timings=(4, 4, 4, 4), breaths=5)
    assert "animateTransform" in svg
    assert 'id="flower"' in svg

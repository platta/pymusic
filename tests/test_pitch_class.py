"""Regression tests for public pitch-class name parsing (PLAT-752)."""

from pkmusic import PitchClass


def test_natural_g_maps_to_pitch_class_7() -> None:
    assert PitchClass.from_name("G").semitone == 7

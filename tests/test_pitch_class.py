"""Regression tests for public pitch-class name parsing (PLAT-752)."""

from pkmusic import PitchClass


def test_natural_g_maps_to_pitch_class_7() -> None:
    assert PitchClass.from_name("G").semitone == 7


def test_f_sharp_maps_to_pitch_class_6_and_preserves_spelling() -> None:
    pitch = PitchClass.from_name("F#")
    assert pitch.semitone == 6
    assert pitch.name == "F#"


def test_g_flat_maps_to_pitch_class_6_and_preserves_spelling() -> None:
    pitch = PitchClass.from_name("Gb")
    assert pitch.semitone == 6
    assert pitch.name == "Gb"

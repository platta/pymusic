"""Smoke tests for the top-level pkmusic package exports."""

import importlib

import pkmusic


def test_all_exports_resolvable():
    for name in pkmusic.__all__:
        assert hasattr(pkmusic, name), f"pkmusic.{name} missing"


def test_all_modules_importable():
    for module in ["semitone", "pitch_class", "pitch", "interval",
                   "chord", "key", "chord_degree"]:
        importlib.import_module(f"pkmusic.theory.{module}")


def test_public_api_types():
    from pkmusic import (Chord, ChordDegree, ChordQuality, Interval,
                         Key, Mode, Pitch, PitchClass, Semitone,
                         distance_semitones)
    # a tiny end-to-end flow: V7 in C major, transposed up a whole step
    v7 = Chord.from_degree(ChordDegree(Key.from_str("C major"), 5),
                           ChordQuality.dominant_seventh)
    a7 = v7.transpose_by(Interval(2))
    assert str(a7) == "A dominant 7th"
    assert [pc.semitone for pc in a7.pitches] == [9, 1, 4, 7]  # A C# E G
    assert isinstance(a7.root_pc, PitchClass)
    assert Semitone(7) == 7
    assert Pitch(69).frequency == 440.0
    assert Mode.major is not Mode.minor
    assert distance_semitones(0, 7) == -5
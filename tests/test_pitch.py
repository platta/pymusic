"""Tests for pkmusic.theory.pitch."""

import pytest

from pkmusic.theory.pitch import Pitch
from pkmusic.theory.pitch_class import PitchClass


class TestPitchFromMidi:
    def test_semitone_and_octave(self):
        p = Pitch(60)
        assert p.semitone == 60
        assert p.octave == 1  # octave = midi // 12 - 4
        assert str(p) == "C1"

    @pytest.mark.parametrize("midi,expected_str", [
        (48, "C0"),
        (60, "C1"),
        (69, "A1"),
        (70, "Bb1"),
        (71, "B1"),
        (72, "C2"),
    ])
    def test_str_names(self, midi, expected_str):
        assert str(Pitch(midi)) == expected_str

    @pytest.mark.parametrize("midi", [-13, -1, 0, 37, 60, 127])
    def test_pitch_class_matches_semitone(self, midi):
        p = Pitch(midi)
        assert p.pitch_class.semitone == midi % 12
        assert p.semitone == midi

    def test_negative_midi_wraps_pitch_class(self):
        p = Pitch(-1)  # one semitone below C
        assert p.pitch_class.semitone == 11
        assert p.pitch_class.name == "B"
        assert p.octave == -5


class TestPitchFromPitchClass:
    def test_pitch_class_with_octave(self):
        p = Pitch(PitchClass.from_name("C"), octave=0)
        assert p.semitone == 48  # (octave + 4) * 12
        assert p.octave == 0
        assert str(p) == "C0"

    @pytest.mark.parametrize("name,octave", [
        ("C", 0),
        ("A", 1),
        ("G", -1),
        ("F#", 3),
    ])
    def test_octave_round_trip(self, name, octave):
        p = Pitch(PitchClass.from_name(name), octave=octave)
        assert p.semitone == PitchClass.from_name(name).semitone + (octave + 4) * 12
        assert p.octave == octave
        assert p.pitch_class.name == name

    def test_negative_octave(self):
        p = Pitch(PitchClass.from_name("C"), octave=-4)
        assert p.semitone == 0
        assert p.octave == -4


class TestPitchFrequency:
    def test_a4_is_440(self):
        assert Pitch(69).frequency == pytest.approx(440.0)

    @pytest.mark.parametrize("midi,expected", [
        (57, 440.0 / 2),   # A3, one octave below A4
        (81, 880.0),       # A5
        (60, 440.0 * 2 ** (-9 / 12)),  # C4-ish reference
    ])
    def test_equal_temperament(self, midi, expected):
        assert Pitch(midi).frequency == pytest.approx(expected)

    def test_frequency_increases_with_semitone(self):
        freqs = [Pitch(m).frequency for m in range(40, 60)]
        assert freqs == sorted(freqs)
        assert len(set(freqs)) == len(freqs)


class TestPitchComparison:
    def test_eq(self):
        assert Pitch(60) == Pitch(60)
        assert not (Pitch(60) == Pitch(61))

    def test_eq_with_other_types(self):
        assert Pitch(60) != 60
        assert Pitch(60) != "C1"

    @pytest.mark.parametrize("a,b,expected", [
        (60, 72, True),
        (72, 60, False),
        (60, 60, False),
    ])
    def test_lt_pitch_and_int(self, a, b, expected):
        assert (Pitch(a) < Pitch(b)) is expected
        assert (Pitch(a) < b) is expected

    def test_hash_and_set(self):
        assert hash(Pitch(60)) == hash(Pitch(60))
        assert len({Pitch(60), Pitch(60), Pitch(61)}) == 2

    def test_repr(self):
        assert repr(Pitch(60)) == "Pitch(semitone=60, C1)"
"""Tests for pkmusic.theory.key."""

import pytest

from pkmusic.theory.key import Key, Mode
from pkmusic.theory.pitch_class import PitchClass


class TestMode:
    @pytest.mark.parametrize("label,expected", [
        ("major", Mode.major),
        ("MAJOR", Mode.major),
        ("ionian", Mode.ionian),
        ("minor", Mode.minor),
        ("aeolian", Mode.aeolian),
        ("dorian", Mode.dorian),
        ("phrygian", Mode.phrygian),
        ("lydian", Mode.lydian),
        ("mixolydian", Mode.mixolydian),
        ("locrian", Mode.locrian),
    ])
    def test_from_str(self, label, expected):
        assert Mode.from_str(label) is expected

    def test_from_str_unknown_raises(self):
        with pytest.raises(ValueError, match="Unknown mode"):
            Mode.from_str("blues")

    def test_step_patterns_sum_to_octave(self):
        for mode in Mode:
            assert sum(mode.steps) == 12
            assert mode.degrees == 7

    def test_ionian_and_aeolian_aliases(self):
        assert Mode.major.steps == Mode.ionian.steps
        assert Mode.minor.steps == Mode.aeolian.steps
        assert Mode.dorian.steps == Mode.minor.steps

    @pytest.mark.parametrize("mode,short", [
        (Mode.major, "major"),
        (Mode.ionian, "major"),
        (Mode.minor, "minor"),
        (Mode.aeolian, "minor"),
        (Mode.dorian, "Dorian"),
        (Mode.locrian, "Locrian"),
    ])
    def test_short_alias(self, mode, short):
        assert mode.short_alias == short


class TestKeyFromStr:
    def test_c_major(self):
        k = Key.from_str("C major")
        assert k.root == PitchClass.from_name("C")
        assert k.mode is Mode.major
        assert k.name == "C major"

    @pytest.mark.parametrize("label,tonic,mode", [
        ("G major", "G", Mode.major),
        ("Eb minor", "Eb", Mode.minor),
        ("Db major", "Db", Mode.major),
        ("f# minor", "F#", Mode.minor),
        ("Bb lydian", "Bb", Mode.lydian),
        ("e dorian", "E", Mode.dorian),
    ])
    def test_parses_note_and_mode(self, label, tonic, mode):
        k = Key.from_str(label)
        assert k.root.name == tonic
        assert k.mode is mode

    @pytest.mark.parametrize("label", ["C", "C major minor", "", "bogus major"])
    def test_malformed_label_raises(self, label):
        with pytest.raises(ValueError):
            Key.from_str(label)

    def test_unknown_mode_raises(self):
        with pytest.raises(ValueError, match="Unknown mode"):
            Key.from_str("C blues")


class TestKeyScale:
    def test_c_major_scale(self):
        assert [pc.name for pc in Key.from_str("C major").scale] == [
            "C", "D", "E", "F", "G", "A", "B"
        ]

    def test_g_major_scale_spelling(self):
        assert [pc.name for pc in Key.from_str("G major").scale] == [
            "G", "A", "B", "C", "D", "E", "F#"
        ]

    def test_a_minor_scale_spelling(self):
        assert [pc.name for pc in Key.from_str("A minor").scale] == [
            "A", "B", "C", "D", "E", "F#", "G"
        ]

    def test_f_sharp_locrian_scale(self):
        assert [pc.name for pc in Key.from_str("F# locrian").scale] == [
            "F#", "G", "A", "B", "C", "D", "E"
        ]

    @pytest.mark.parametrize("label", [
        "C major", "G major", "D major", "A major", "E major", "B major",
        "F# major", "C# major", "A minor", "E minor", "D minor", "G minor",
    ])
    def test_scale_semitones_match_scale_property(self, label):
        k = Key.from_str(label)
        assert k.scale_semitones == [pc.semitone for pc in k.scale]

    @pytest.mark.parametrize("label", ["C major", "G major", "D major", "A minor"])
    def test_scale_semitones_are_distinct_and_wrap(self, label):
        semi = Key.from_str(label).scale_semitones
        assert len(set(semi)) == 7
        assert all(0 <= s < 12 for s in semi)

    def test_degree_offsets_span_one_octave(self):
        offsets = Key.from_str("C major").degree_offsets
        assert offsets == [0, 2, 4, 5, 7, 9, 11, 12]

    @pytest.mark.parametrize("index,expected", [
        (1, "C"), (2, "D"), (3, "E"), (4, "F"), (5, "G"), (6, "A"), (7, "B"),
    ])
    def test_degree_accessor(self, index, expected):
        assert Key.from_str("C major").degree(index).name == expected

    @pytest.mark.parametrize("index", [0, 8, -1, 100])
    def test_degree_out_of_range_raises(self, index):
        with pytest.raises(ValueError, match="1–7"):
            Key.from_str("C major").degree(index)
        with pytest.raises(ValueError, match="1–7"):
            Key.from_str("C major").degree_semitone(index)

    @pytest.mark.parametrize("index,expected", [
        (1, 7), (3, 11), (5, 2), (7, 6),
    ])
    def test_degree_semitone_g_major(self, index, expected):
        assert Key.from_str("G major").degree_semitone(index) == expected

    def test_degree_semitone_a_minor(self):
        k = Key.from_str("A minor")
        assert [k.degree_semitone(i) for i in range(1, 8)] == [9, 11, 0, 2, 4, 6, 7]


class TestKeyEquality:
    def test_same_root_and_mode_are_equal(self):
        assert Key.from_str("C major") == Key.from_str("C major")
        assert Key.from_str("C MAJOR") == Key(root=PitchClass(0, "C"))

    def test_different_mode_not_equal(self):
        assert Key.from_str("C major") != Key.from_str("C minor")

    def test_different_root_not_equal(self):
        assert Key.from_str("C major") != Key.from_str("D major")

    def test_eq_with_other_types(self):
        assert Key.from_str("C major") != "C major"

    def test_hashable(self):
        keys = {Key.from_str("C major"), Key.from_str("C major"), Key.from_str("D major")}
        assert len(keys) == 2
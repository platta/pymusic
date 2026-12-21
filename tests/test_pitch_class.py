"""Tests for pkmusic.theory.pitch_class."""

import pytest

from pkmusic.theory.interval import Interval
from pkmusic.theory.pitch_class import PitchClass

# All twelve chromatic positions, spelled conventionally.
CHROMATIC = [
    ("C", 0), ("C#", 1), ("Db", 1), ("D", 2), ("D#", 3), ("Eb", 3),
    ("E", 4), ("F", 5), ("F#", 6), ("Gb", 6), ("G", 7), ("G#", 8),
    ("Ab", 8), ("A", 9), ("A#", 10), ("Bb", 10), ("B", 11),
]


class TestPitchClassFromName:
    @pytest.mark.parametrize("name,semitone", CHROMATIC)
    def test_spelling_and_semitone(self, name, semitone):
        pc = PitchClass.from_name(name)
        assert pc.semitone == semitone
        assert pc.name == name

    @pytest.mark.parametrize("name,semitone", [
        ("Cb", 11), ("B#", 0), ("E#", 5), ("Fb", 4),
        ("F##", 7), ("Bbb", 9), ("Cbb", 10),
    ])
    def test_accidental_and_enharmonic_spellings(self, name, semitone):
        pc = PitchClass.from_name(name)
        assert pc.semitone == semitone
        assert pc.name == name

    @pytest.mark.parametrize("entered", ["c", "C", " c "])
    def test_case_and_whitespace_insensitive(self, entered):
        assert PitchClass.from_name(entered) == PitchClass(0, "C")

    @pytest.mark.parametrize("entered", ["gb", "GB"])
    def test_accidental_casing_preserved(self, entered):
        assert PitchClass.from_name(entered).name == "Gb"

    @pytest.mark.parametrize("name", ["H", "X", "", "C4", "cbx", "do"])
    def test_unknown_name_raises(self, name):
        with pytest.raises(ValueError, match="Unknown note name"):
            PitchClass.from_name(name)


class TestPitchClassFromSemitone:
    @pytest.mark.parametrize("semitone", range(12))
    def test_canonical_names(self, semitone):
        expected = ["C", "Db", "D", "Eb", "E", "F",
                    "Gb", "G", "Ab", "A", "Bb", "B"][semitone]
        pc = PitchClass.from_semitone(semitone)
        assert pc.semitone == semitone
        assert pc.name == expected

    @pytest.mark.parametrize("semitone,expected", [
        (12, "C"), (13, "Db"), (24, "C"),   # wrap forwards
        (-1, "B"), (-12, "C"), (-13, "B"),  # wrap backwards
    ])
    def test_wrapping(self, semitone, expected):
        assert PitchClass.from_semitone(semitone).name == expected

    def test_direct_constructor_reduces_semitone(self):
        assert PitchClass(14, "D").semitone == 2
        assert PitchClass(-1, "B").semitone == 11


class TestPitchClassArithmetic:
    @pytest.mark.parametrize("start,amount,expected_name", [
        ("C", 7, "G"),      # C → G, a perfect fifth
        ("G", 5, "C"),      # G + 5 wraps to C
        ("B", 1, "C"),      # B + 1 wraps to C
        ("C", 11, "B"),
    ])
    def test_add_int_wraps(self, start, amount, expected_name):
        pc = PitchClass.from_name(start) + amount
        assert pc.name == expected_name
        assert pc.semitone == PitchClass.from_name(expected_name).semitone

    @pytest.mark.parametrize("start,amount,expected_name", [
        ("C", 1, "B"),      # backwards past C
        ("G", 7, "C"),
    ])
    def test_sub_int_wraps(self, start, amount, expected_name):
        pc = PitchClass.from_name(start) - amount
        assert pc.name == expected_name

    @pytest.mark.parametrize("amount,expected_name", [
        (7, "G"), (0, "C"), (5, "F"),
    ])
    def test_add_interval_uses_default_spelling(self, amount, expected_name):
        pc = PitchClass.from_name("C") + Interval(amount)
        assert pc.name == expected_name
        assert pc.semitone == PitchClass.from_name(expected_name).semitone

    def test_sub_interval(self):
        pc = PitchClass.from_name("C") - Interval(2)
        assert pc.name == "Bb"

    def test_neg_wraps_mod_12(self):
        assert (-PitchClass.from_name("G")).semitone == 5
        assert (-PitchClass(0, "C")).semitone == 0

    def test_result_stays_in_octave(self):
        for start in range(12):
            for amount in range(-24, 25):
                assert 0 <= (PitchClass(start, "C") + amount).semitone < 12


class TestPitchClassComparison:
    def test_eq_compares_semitone_only(self):
        # enharmonic spellings are equal as pitch classes
        assert PitchClass.from_name("C#") == PitchClass.from_name("Db")
        assert PitchClass(0, "C") == PitchClass(12, "X")

    def test_eq_with_int(self):
        assert PitchClass(7, "G") == 7
        assert not (PitchClass(7, "G") == 8)

    def test_eq_with_unrelated_type(self):
        assert PitchClass(7, "G") != "G"

    @pytest.mark.parametrize("a,b,expected", [
        (0, 7, True), (7, 0, False), (3, 3, False),
    ])
    def test_lt(self, a, b, expected):
        assert (PitchClass(a, "C") < PitchClass(b, "C")) is expected
        assert (PitchClass(a, "C") < b) is expected

    def test_total_ordering(self):
        pcs = [PitchClass(7, "G"), PitchClass(0, "C"), PitchClass(11, "B")]
        assert sorted(pcs) == [PitchClass(0, "C"), PitchClass(7, "G"), PitchClass(11, "B")]
        assert PitchClass(0, "C") <= PitchClass(0, "C")

    def test_hash_and_set_dedup_enharmonics(self):
        assert hash(PitchClass.from_name("C#")) == hash(PitchClass.from_name("Db"))
        assert len({PitchClass.from_name("C#"), PitchClass.from_name("Db")}) == 1

    def test_repr_and_str(self):
        pc = PitchClass(7, "G")
        assert str(pc) == "G"
        assert repr(pc) == "PitchClass('G', semitone=7)"
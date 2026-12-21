"""Tests for pkmusic.theory.chord_degree."""

import pytest

from pkmusic.theory.chord_degree import ChordDegree, _normalize_degree, _to_roman
from pkmusic.theory.key import Key


C_MAJOR = Key.from_str("C major")
A_MINOR = Key.from_str("A minor")


class TestChordDegreeBasics:
    def test_fifth_degree_of_c_major_is_g(self):
        d5 = ChordDegree(C_MAJOR, 5)
        assert d5.index == 5
        assert d5.semitone == 7
        assert str(d5) == "G"
        assert d5.pitch_class_name == "G"
        assert int(d5) == 7

    def test_tonic_degree(self):
        d1 = ChordDegree(C_MAJOR, 1)
        assert d1.semitone == 0
        assert str(d1) == "C"
        assert d1.roman == "I"

    def test_key_accessor(self):
        assert ChordDegree(C_MAJOR, 3).key == C_MAJOR

    def test_degree_of_relative_minor(self):
        # dominant of A minor is E
        d5 = ChordDegree(A_MINOR, 5)
        assert d5.semitone == 4
        assert str(d5) == "E"

    @pytest.mark.parametrize("index,roman", [
        (1, "I"), (2, "ii"), (3, "iii"), (4, "IV"),
        (5, "V"), (6, "vi"), (7, "vii°"),
    ])
    def test_roman_numerals(self, index, roman):
        assert ChordDegree(C_MAJOR, index).roman == roman

    @pytest.mark.parametrize("index,interval_name", [
        (1, "Unison"),
        (2, "Major second"),
        (4, "Perfect fourth"),
        (5, "Pure fifth"),
        (7, "Major seventh"),
    ])
    def test_interval_from_tonic(self, index, interval_name):
        assert ChordDegree(C_MAJOR, index).interval_from_tonic == interval_name

    def test_repr(self):
        assert repr(ChordDegree(C_MAJOR, 5)) == "ChordDegree(KEY=C major, V (G))"


class TestChordDegreeNormalization:
    @pytest.mark.parametrize("index,expected", [
        (8, 1),    # 8 = tonic of next octave
        (9, 2),
        (14, 7),
        (0, 7),    # 0 wraps to the leading tone
        (-5, 2),   # documented example: -5 = II
        (7, 7),
    ])
    def test_degrees_wrap_into_one_seventh(self, index, expected):
        assert _normalize_degree(index) == expected
        assert ChordDegree(C_MAJOR, index).index == expected

    def test_wrapped_degree_matches_original(self):
        assert ChordDegree(C_MAJOR, 8) == ChordDegree(C_MAJOR, 1)
        assert ChordDegree(C_MAJOR, 5) == ChordDegree(C_MAJOR, 12)

    def test_to_roman_handles_out_of_range(self):
        assert _to_roman(9) == "ii"


class TestChordDegreeEquality:
    def test_same_key_and_index_are_equal(self):
        assert ChordDegree(C_MAJOR, 5) == ChordDegree(C_MAJOR, 5)

    def test_different_key_not_equal(self):
        assert ChordDegree(C_MAJOR, 5) != ChordDegree(A_MINOR, 5)

    def test_different_index_not_equal(self):
        assert ChordDegree(C_MAJOR, 5) != ChordDegree(C_MAJOR, 4)

    def test_eq_with_other_types(self):
        assert ChordDegree(C_MAJOR, 5) != 5

    def test_hashable(self):
        degrees = {ChordDegree(C_MAJOR, 5), ChordDegree(C_MAJOR, 5), ChordDegree(C_MAJOR, 3)}
        assert len(degrees) == 2
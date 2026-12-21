"""Tests for pkmusic.theory.interval."""

import pytest

from pkmusic.theory.interval import Interval


class TestIntervalConstruction:
    def test_default_is_unison_semitones(self):
        i = Interval()
        assert i.semitones == 0
        assert i.name is None
        assert int(i) == 0

    @pytest.mark.parametrize("semitones", range(13))
    def test_valid_range_zero_to_twelve(self, semitones):
        assert Interval(semitones).semitones == semitones

    @pytest.mark.parametrize("semitones", [-1, -12, 13, 100])
    def test_out_of_range_raises(self, semitones):
        with pytest.raises(ValueError, match="0–12"):
            Interval(semitones)

    def test_explicit_name_is_kept(self):
        i = Interval(6, name="augmented fourth")
        assert i.semitones == 6
        assert i.name == "augmented fourth"

    @pytest.mark.parametrize("semitones,expected", [
        (0, "unison"),
        (1, "minor second"),
        (2, "major second"),
        (3, "augmented second"),  # first registry match wins
        (4, "major third"),
        (5, "perfect fourth"),
        (6, "augmented fourth"),
        (7, "pure fifth"),
        (8, "minor sixth"),
        (9, "major sixth"),
        (10, "augmented sixth"),
        (11, "major seventh"),
        (12, "octave"),
    ])
    def test_name_auto_lookup_from_semitones(self, semitones, expected):
        assert Interval(semitones).name == expected

    def test_from_semitones_factory(self):
        i = Interval.from_semitones(7)
        assert int(i) == 7
        assert i.name == "pure fifth"

    @pytest.mark.parametrize("name", [
        "major third", "MAJOR THIRD", "  Major Third ",
    ])
    def test_from_name_is_case_and_space_insensitive(self, name):
        i = Interval.from_name(name)
        assert i.semitones == 4
        assert i.name == "major third"

    def test_from_name_unknown_raises(self):
        with pytest.raises(ValueError, match="Unknown interval name"):
            Interval.from_name("quarter tone")


class TestIntervalArithmetic:
    @pytest.mark.parametrize("a,b,expected", [
        (4, 5, 9),
        (7, 5, 12),
        (8, 4, 12),
    ])
    def test_add_int(self, a, b, expected):
        assert int(Interval(a) + b) == expected

    def test_add_interval(self):
        result = Interval(7) + Interval(5)
        assert int(result) == 12
        assert result.name == "__computed__7+5"

    @pytest.mark.parametrize("a,b,expected", [
        (7, 5, 2),
        (4, 1, 3),
    ])
    def test_sub_int(self, a, b, expected):
        assert int(Interval(a) - b) == expected

    def test_sub_interval(self):
        result = Interval(7) - Interval(5)
        assert int(result) == 2
        assert result.name == "__computed__7-5"

    def test_sub_negative_result_raises(self):
        with pytest.raises(ValueError):
            Interval(2) - 5

    def test_add_beyond_octave_raises(self):
        with pytest.raises(ValueError):
            Interval(7) + 6


class TestIntervalComparison:
    def test_eq_with_int(self):
        assert Interval(7) == 7
        assert not (Interval(7) == 8)

    def test_eq_with_interval(self):
        assert Interval(7) == Interval(7)
        assert Interval(4, name="major third") == Interval(4, name="different")

    def test_eq_with_unrelated_type(self):
        assert Interval(7) != "7"

    def test_hash_by_semitones(self):
        assert hash(Interval(7)) == hash(Interval(7, name="pure fifth"))
        assert len({Interval(4), Interval(4, name="major third")}) == 1


class TestIntervalInversion:
    @pytest.mark.parametrize("semitones,expected", [
        (0, 0),    # unison inverts to itself
        (5, 7),    # fourth ↔ fifth
        (7, 5),
        (4, 8),
        (12, 0),   # octave inverts to unison
    ])
    def test_invert_within_octave(self, semitones, expected):
        assert int(Interval(semitones).invert()) == expected


class TestIntervalFormatting:
    def test_str_with_name(self):
        assert str(Interval.from_name("major third")) == "Major third"

    def test_str_without_name(self):
        i = Interval(4)
        i.name = None  # every constructible 0–12 interval auto-gets a name
        assert str(i) == "4 semitones"

    def test_repr(self):
        assert repr(Interval(4, name="major third")) == "Interval(4, name='major third')"
        unnamed = Interval(4)
        unnamed.name = None
        assert repr(unnamed) == "Interval(4)"

    def test_name_human_capitalizes(self):
        assert Interval(7, name="perfect fifth").name_human == "Perfect fifth"
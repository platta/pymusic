"""Tests for pkmusic.theory.semitone."""

import pytest

from pkmusic.theory.interval import Interval
from pkmusic.theory.semitone import Semitone, distance_semitones


class TestSemitoneConstruction:
    @pytest.mark.parametrize("value", range(12))
    def test_values_in_range_are_identity(self, value):
        assert int(Semitone(value)) == value

    @pytest.mark.parametrize("value,expected", [
        (12, 0),    # wrap around the chromatic circle
        (13, 1),
        (24, 0),
        (-1, 11),   # backwards past C wraps to B
        (-12, 0),
        (-13, 11),
        (100, 4),
    ])
    def test_values_wrap_mod_12(self, value, expected):
        assert int(Semitone(value)) == expected

    def test_from_semitone_instance(self):
        assert int(Semitone(Semitone(7))) == 7

    def test_from_steps_factory(self):
        assert int(Semitone.from_steps(15)) == 3
        assert int(Semitone.from_steps(-3)) == 9

    def test_repr_and_str(self):
        s = Semitone(7)
        assert repr(s) == "Semitone(7)"
        assert str(s) == "7"


class TestSemitoneArithmetic:
    @pytest.mark.parametrize("a,b,expected", [
        (5, 2, 7),
        (7, 5, 0),    # wrap: G + 5 semitones = C
        (10, 4, 2),
        (0, 11, 11),
    ])
    def test_add_semitones(self, a, b, expected):
        assert (Semitone(a) + Semitone(b)) == expected

    @pytest.mark.parametrize("a,b,expected", [
        (5, 2, 3),
        (1, 3, 10),   # wrap backwards past C
        (0, 1, 11),
    ])
    def test_sub_semitones(self, a, b, expected):
        assert (Semitone(a) - Semitone(b)) == expected

    def test_add_int(self):
        assert (Semitone(5) + 2) == 7
        assert (Semitone(11) + 1) == 0

    def test_sub_int(self):
        assert (Semitone(1) - 2) == 11
        assert (Semitone(5) - 5) == 0

    def test_add_interval(self):
        assert (Semitone(10) + Interval(5)) == 3

    def test_sub_interval(self):
        assert (Semitone(2) - Interval(5)) == 9

    def test_rsub_int(self):
        assert (3 - Semitone(10)) == 5  # (3 - 10) mod 12

    def test_mul_and_rmul(self):
        assert (Semitone(10) * 2) == 8
        assert (2 * Semitone(7)) == 2

    def test_result_always_in_range(self):
        for a in range(12):
            for b in range(-24, 25):
                assert 0 <= int(Semitone(a) + b) < 12
                assert 0 <= int(Semitone(a) - b) < 12

    @pytest.mark.parametrize("op", ["add", "sub"])
    def test_unsupported_operand_type_raises(self, op):
        s = Semitone(3)
        with pytest.raises(TypeError):
            if op == "add":
                s + "x"
            else:
                s - 1.5


class TestSemitoneComparison:
    def test_eq_with_int_and_semitone(self):
        assert Semitone(7) == 7
        assert Semitone(7) == Semitone(7)
        assert Semitone(19) == 7  # reduced before comparison
        assert not (Semitone(7) == 8)

    def test_eq_with_unrelated_type_is_false(self):
        assert not (Semitone(7) == "7")
        assert Semitone(7) != "7"

    @pytest.mark.parametrize("a,b,expected", [
        (3, 7, True),
        (7, 3, False),
        (7, 7, False),
    ])
    def test_lt_with_int(self, a, b, expected):
        assert (Semitone(a) < b) is expected

    def test_ordering_via_total_ordering(self):
        assert Semitone(3) <= Semitone(3)
        assert Semitone(8) > Semitone(2)
        assert sorted([Semitone(9), Semitone(1), Semitone(5)]) == [
            Semitone(1), Semitone(5), Semitone(9)
        ]

    def test_hash_matches_reduced_value(self):
        assert hash(Semitone(12)) == hash(Semitone(0))
        assert len({Semitone(0), Semitone(12), Semitone(24)}) == 1


class TestDistanceSemicones:
    @pytest.mark.parametrize("a,b,expected", [
        (0, 0, 0),     # same pitch
        (3, 3, 0),
        (0, 7, -5),    # C→G: shortest arc is 5 down
        (7, 0, 5),     # G→C: 5 up
        (0, 6, -6),    # tritone tie resolves negative
        (6, 0, -6),
        (11, 0, 1),    # B→C is one semitone up
        (0, 11, -1),
        (10, 2, 4),    # wraps past C
        (2, 10, -4),
    ])
    def test_directed_distance(self, a, b, expected):
        assert distance_semitones(a, b) == expected

    def test_accepts_semitone_objects(self):
        assert distance_semitones(Semitone(0), Semitone(7)) == -5
        assert distance_semitones(0, Semitone(7)) == -5

    def test_all_pairs_within_shortest_arc_bounds(self):
        for a in range(12):
            for b in range(12):
                assert -6 <= distance_semitones(a, b) <= 5
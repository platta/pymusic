"""Regression tests for ``pkmusic.theory.semitone`` (PLAT-598).

``Semitone.__add__`` and ``Semitone.__sub__`` guard on
``isinstance(other, (Semitone, Interval))`` but the module never bound the
``Interval`` name, so evaluating that guard raised ``NameError`` for *every*
arithmetic call — even ``Semitone + Semitone``.

These tests pin the mixed-mode behaviour (reduce mod 12) and, by existing,
pin that the reference resolves.
"""

from __future__ import annotations

from pkmusic.theory.interval import Interval
from pkmusic.theory.semitone import Semitone


def test_semitone_add_interval_reduces_mod_12() -> None:
    """Semitone + Interval stays in [0, 11] instead of raising NameError."""
    assert Semitone(7) + Interval(semitones=7) == Semitone(2)


def test_semitone_sub_interval_reduces_mod_12() -> None:
    """Semitone - Interval wraps backwards instead of raising NameError."""
    assert Semitone(2) - Interval(semitones=7) == Semitone(7)


def test_semitone_add_semitone_still_works() -> None:
    """Control: the guard must not break the same-type path either."""
    assert Semitone(7) + Semitone(5) == Semitone(0)
    assert Semitone(7) - Semitone(5) == Semitone(2)

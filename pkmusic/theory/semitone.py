"""12-TET equal temperament primitive unit: one chromatic step.

In 12-TET every pitch lives on a circle of twelve steps. All higher-level
types are built by offsetting from that circle so transposition and chord
construction are musically meaningful rather than blind offsets.
"""

from __future__ import annotations

import functools

from pkmusic.theory.interval import Interval


@functools.total_ordering
class Semitone:
    """Exactly one step on the chromatic scale (0 ≤ n < 12).

    All arithmetic wraps mod 12 so semitones are always in [0, 11].

    Examples
        >>> s = Semitone(7)  # a diatonic fifth from C → G is 7 semitones
        >>> int(s)
        7
        >>> Semitone(5) + 2  # wrap around the chromatic circle
        Semitone(7)
        >>> Semitone(1) - 2  # backwards past C wraps to B
        Semitone(11)
    """

    __slots__ = ("_value",)

    def __init__(self, value: int | Semitone) -> None:
        self._value: int = int(value) % 12

    # ── factory helpers ────────────────────────────────────────────────────

    @classmethod
    def from_steps(cls, steps: int) -> "Semitone":
        """Create from integer semitones (reduces mod 12)."""
        return cls(steps)

    # ── arithmetic (invariant: always reduce mod 12) ───────────────────────

    def __int__(self) -> int:
        return self._value

    def __add__(self, other: object) -> "Semitone":
        if isinstance(other, (Semitone, Interval, int)):
            return Semitone(self._value + int(other))  # type: ignore[arg-type]
        return NotImplemented

    def __radd__(self, other: object) -> "Semitone":
        return self.__add__(other)

    def __sub__(self, other: object) -> "Semitone":
        if isinstance(other, (Semitone, Interval, int)):
            return Semitone(self._value - int(other))  # type: ignore[arg-type]
        return NotImplemented

    def __rsub__(self, other: object) -> "Semitone":
        if isinstance(other, (int, Semitone)):
            return Semitone(int(other) - self._value)
        return NotImplemented

    def __mul__(self, other: object) -> "Semitone":
        if isinstance(other, int):
            return Semitone(self._value * other)
        return NotImplemented

    def __rmul__(self, other: object) -> "Semitone":
        return self.__mul__(other)

    # ── comparison (compare reduced semitone value) ────────────────────────

    def __eq__(self, other: object) -> bool:
        if isinstance(other, (int, Semitone)):
            return self._value == int(other)  # type: ignore[arg-type]
        return False

    def __lt__(self, other: object) -> bool:
        if isinstance(other, (int, Semitone)):
            return self._value < int(other)  # type: ignore[arg-type]
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self._value)

    def __repr__(self) -> str:
        return f"Semitone({self._value})"

    def __str__(self) -> str:
        return str(self._value)


def distance_semitones(a: int | Semitone, b: int | Semitone) -> int:
    """Directed (signed) semitone distance from *a* **toward** *b*.

    Returns a value in ``(-6 .. +6]`` — the shortest circle arc.

    Examples
        >>> distance_semitones(0, 7)   # C to G
        -5
        >>> distance_semitones(7, 0)   # G back to C
        5
    """
    a_norm: int = int(a) % 12
    b_norm: int = int(b) % 12
    dist: int = (b_norm - a_norm + 6) % 12 - 6
    return dist

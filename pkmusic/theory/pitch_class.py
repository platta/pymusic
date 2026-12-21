"""Pitch class: abstract note name independent of octave (C-D-E-F-G-A-B).

In 12-TET a PitchClass sits at exactly one position on the chromatic circle.
Note names map onto semitone offsets from C (our zero-reference):

    C=0, C#=Db=1, D=2, Eb=D#x3, E=4, F=5, F#=Gbx6, G=7, Ab=G#=8,
    A=9, Bb=A#=10, B=11.

Sharps and flats are spelled exactly as entered (no auto-remapping).
"""

from __future__ import annotations

import functools

from pkmusic.theory.interval import Interval


# Canonical spelling: C D E F G A B with conventional single accidentals.
_NATURAL_NAMES: list[str] = ["C", "D", "E", "F", "G", "A", "B"]
# Map name prefix (base note letter) to diatonic degree in C major
_NAME_TO_DEGREE: dict[str, int] = {name.lower(): i for i, name in enumerate(_NATURAL_NAMES)}
# Map note name (lower-cased) → semitone offset from C.
_NAME_TO_SEMITONE: dict[str, int] = {
    # naturals
    "c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11,
    # sharps / flats
    "c#": 1, "db": 1,
    "d#": 3, "eb": 3,
    "e#": 5, "fb": 4,
    "f#": 6, "gb": 6,
    "g#": 8, "ab": 8,
    "a#": 10, "bb": 10,
    "b#": 0, "cb": 11,
    # a couple of common double accidentals
    "f##": 7, "bbb": 9, "cbb": 10,
}


@functools.total_ordering
class PitchClass:
    """A note on the chromatic circle (0–11), independent of octave.

    Examples
        >>> c = PitchClass.from_name("C")
        >>> g = PitchClass.from_name("G")
        >>> c + 7            # C→G is a perfect fifth (up 7 semitones)
        PitchClass('G', semitone=7)
        >>> str(c)
        'C'
    """

    __slots__ = ("_semitone", "_spelling")

    def __init__(self, semitone: int, spelling: str) -> None:
        self._semitone: int = semitone % 12
        # Preserve accidental casing (e.g. "Gb" not "GB").
        self._spelling: str = spelling[0].upper() + spelling[1:] if len(spelling) > 1 else spelling.upper()

    @classmethod
    def from_name(cls, name: str) -> "PitchClass":
        """Create a PitchClass from conventional note-name spelling.

        Accepts C-major diatonic naturals plus sharps/flats/accidentals.
        Output is canonical: first letter uppercase, accidentals lowercase
        (e.g. ``"gb"`` or ``"Gb"`` → ``PitchClass(7, "Gb")``).
        
        Raises
            ValueError if *name* is unmappable.
        """
        key: str = name.strip().lower()
        semitone: int | None = _NAME_TO_SEMITONE.get(key)
        if semitone is None:
            raise ValueError(f"Unknown note name: {name!r}")
        # Canonical spelling: first letter uppercase, accidentals lowercase
        # exactly as entered (e.g. "gb"/"GB" → "Gb", "f##" → "F##").
        spelling: str = key[0].upper() + key[1:]
        return cls(semitone, spelling)

    @classmethod
    def from_semitone(cls, semitone: int) -> "PitchClass":
        """Create a PitchClass by raw semitone offset (C = 0)."""
        note_names: list[str] = ["C", "Db", "D", "Eb", "E", "F",
                                  "Gb", "G", "Ab", "A", "Bb", "B"]
        return cls(semitone % 12, note_names[semitone % 12])

    # ── accessors ──────────────────────────────────────────────────────────

    @property
    def semitone(self) -> int:
        """Pure semitone position on the chromatic circle."""
        return self._semitone

    @property
    def name(self) -> str:
        return self._spelling

    # ── arithmetic (on the chromatic circle) ───────────────────────────────

    def __add__(self, amount: int | "Interval") -> "PitchClass":
        if isinstance(amount, Interval):
            amount = int(amount)
        new_semitone: int = (self._semitone + amount) % 12
        note_names: list[str] = ["C", "Db", "D", "Eb", "E", "F",
                                  "Gb", "G", "Ab", "A", "Bb", "B"]
        return PitchClass(new_semitone, note_names[new_semitone])

    def __sub__(self, amount: int | "Interval") -> "PitchClass":
        if isinstance(amount, Interval):
            amount = int(amount)
        new_semitone: int = (self._semitone - amount) % 12
        note_names: list[str] = ["C", "Db", "D", "Eb", "E", "F",
                                  "Gb", "G", "Ab", "A", "Bb", "B"]
        return PitchClass(new_semitone, note_names[new_semitone])

    def __radd__(self, amount: object) -> "PitchClass":  # pragma: no cover
        return self.__add__(amount)

    def __neg__(self) -> "PitchClass":
        return PitchClass(-self._semitone, self._spelling)

    # ── ordering and equality ──────────────────────────────────────────────

    def __eq__(self, other: object) -> bool:
        if isinstance(other, PitchClass):
            return self._semitone == other._semitone
        if isinstance(other, int):
            return self._semitone == other
        return NotImplemented

    def __lt__(self, other: object) -> bool:  # type: ignore[override]
        if isinstance(other, PitchClass):
            return self._semitone < other._semitone
        if isinstance(other, int):
            return self._semitone < other
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self._semitone)

    def __repr__(self) -> str:
        return f"PitchClass({self.name!r}, semitone={self.semitone})"

    def __str__(self) -> str:
        return self.name


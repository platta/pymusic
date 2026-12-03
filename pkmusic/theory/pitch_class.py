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


# Canonical spelling: C D F G (naturals), E-B-A sharp-ed, F-C-G-D-A-E-B flat-ed
_NATURAL_NAMES: list[str] = ["C", "D", "E", "F", "G", "A", "B"]
# Map name prefix (base note letter) to diatonic degree in C major
_NAME_TO_DEGREE: dict[str, int] = {name.lower(): i for i, name in enumerate(_NATURAL_NAMES)}
# Accidental map for note → base semitone offset within C-major (diatonic)
_NAME_TO_SEMITONE: dict[str, int] = {
    "c": 0, "db": 1, "b#": 1, "d": 2, "eb": 3, "d#x": 4, "e": 4,
    "f": 5, "cb": 5, "e#": 6, "fb": 6, "gb": 7, "f#": 7, "a#": 8,
    "e#b": 9, "g": 9, "ab": 10, "f##": 10, "a": 10, "bbb": 11,
}


@functools.total_ordering
class PitchClass:
    """A note on the chromatic circle (0–11), independent of octave.

    Examples
        >>> c = PitchClass.from_name("C")
        >>> g = PitchClass.from_name("G")
        >>> +c + 7       # C→G is a perfect fifth (up 7)
        Semitone(7)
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
        # Build canonical spelling from the key's accidental encoding.
        if len(key) == 1:                    # natural note letter (e.g. "c")
            spelling = key.upper()
        elif key.endswith("xb"):              # double flat at semitone 9 (e.g. "exb")
            spelling = key[0].upper() + "bb"
        elif key[-1] == "b":                 # single flat encoded as last char
            spelling = key[0].upper() + "b"
        elif key.endswith("#x"):              # double-sharp (encoded as "#x")
            spelling = key[0].upper() + "##"
        elif "sx" in key or "xb" in key:     # other double-sharp variant
            spelling = key[0].upper() + "#"
        else:                                 # single sharp encoded as last char
            spelling = key[0].upper() + key[1]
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
            return PitchClass(self._semitone + int(amount), self._spelling)  # type: ignore[arg-type]
        new_semitone: int = (self._semitone + amount) % 12
        note_names: list[str] = ["C", "Db", "D", "Eb", "E", "F",
                                  "Gb", "G", "Ab", "A", "Bb", "B"]
        return PitchClass(new_semitone, note_names[new_semitone])

    def __sub__(self, amount: int | "Interval") -> "PitchClass":
        if isinstance(amount, Interval):
            return PitchClass(self._semitone - int(amount), self._spelling)  # type: ignore[arg-type]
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
        if isinstance(other, (int, PitchClass)):
            return self._semitone == int(other)
        return NotImplemented

    def __lt__(self, other: object) -> bool:  # type: ignore[override]
        if isinstance(other, (int, PitchClass)):
            return self.semitone < int(other)  # type: ignore[arg-type]
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self._semitone)

    def __repr__(self) -> str:
        return f"PitchClass({self.name!r}, semitone={self.semitone})"

    def __str__(self) -> str:
        return self.name


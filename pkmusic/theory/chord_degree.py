"""Scale degree: a labelled position inside a diatonic Key (I, II, III…).

A **ChordDegree** captures the musically meaningful offset from any scale
degree to another — for example "the fifth degree within C‑major" is the
pitch class G (G = 7 semitones above C), and the interval between them is
a ``perfect fifth``.
"""

from __future__ import annotations


class ChordDegree:
    """A scale degree in a given Key: labelled by Roman numeral and quality.

    Examples
        >>> from pkmusic.theory.key import Key
        >>> c_major = Key.from_str("C major")
        >>> d5 = ChordDegree(c_major, 5)   # the fifth degree → G
        >>> str(d5)
        'G'
    """

    __slots__ = ("_key", "_index", "_degree_label")

    def __init__(self, key: "Key", index: int) -> None:  # noqa: F821
        self._key: Key = key
        self._index: int = _normalize_degree(index)
        self._degree_label: str = _to_roman(self._index)

    @property
    def key(self) -> "Key":
        """The parent :class:`Key`."""
        return self._key

    @property
    def index(self) -> int:
        """Scale‑degree number (1 = tonic, 7 = leading tone)."""
        return self._index

    @property
    def semitone(self) -> int:
        """Pitch class of this degree expressed as a chromatic offset (0–11)."""
        return self._key.degree_semitone(self._index)

    @property
    def pitch_class_name(self) -> str:
        """Canonical spelling from C‑major (e.g. ``"G"``)."""
        from pkmusic.theory.pitch_class import PitchClass
        return PitchClass.from_semitone(self.semitone).name  # type: ignore[no-any-return]

    @property
    def interval_from_tonic(self) -> str:
        """Named interval from tonic to this degree (e.g. ``"perfect fifth"``)."""
        from pkmusic.theory.interval import Interval
        return Interval(semitones=self.semitone).name_human  # type: ignore[no-any-return]

    @property
    def roman(self) -> str:
        """Uppercase Roman numeral (e.g. ``"V"`` for major quality, ``"v"`` for minor)."""
        return self._degree_label.capitalize()

    def __int__(self) -> int:
        return self.semitone

    def __eq__(self, other: object) -> bool:
        if isinstance(other, ChordDegree):
            return self._key == other._key and self._index == other._index  # type: ignore[attr-defined]
        return NotImplemented

    def __hash__(self) -> int:
        return hash((self._key, self._index))  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return f"ChordDegree(KEY={self._key.name}, {self.roman} ({self.pitch_class_name}))"  # type: ignore[name-defined]

    def __str__(self) -> str:
        return self.pitch_class_name


# ── helpers ────────────────────────────────────────────────────────────────

def _normalize_degree(index: int) -> int:
    """Wrap degrees outside [1‑7] back into range (8 = 1, −5 = II, etc.)."""
    return ((index - 1) % 7) + 1


_ROMAN_ARABIC: list[tuple[int, ...]] = [
    (1, "I"),
    (2, "ii"),
    (3, "iii"),
    (4, "IV"),
    (5, "V"),
    (6, "vi"),
    (7, "vii°"),
]


def _to_roman(index: int) -> str:
    """Convert scale degree (1‑7) to lowercase Roman numeral with quality hint."""
    if not 1 <= index <= 7:
        normalized = _normalize_degree(index)
    else:
        normalized = index
    _, label = _ROMAN_ARABIC[normalized - 1]
    return label

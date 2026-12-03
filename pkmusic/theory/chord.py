"""Chords and chord progressions built from pitch classes at scale degrees.

A **ChordQuality** describes the internal structure of a triad or seventh-chord
in semitone steps (root → third, root → fifth, etc.).  A **Chord** combines
quality with a parent key so we can both *name* each component by degree and
*transpose* the whole thing chromatically.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from pkmusic.theory.pitch_class import PitchClass
from pkmusic.theory.interval import Interval


# ── helpers ────────────────────────────────────────────────────────────────

def _resolve_pitch_class_from_semitone(semitone: int, parent_key: "Key") -> PitchClass:  # type: ignore[name-defined]
    """Map *semitone* to a PitchClass using the diatonic spelling of *parent_key*.

    When multiple diatonic degrees share the same semitone value (possible in
    keys with sharps/flats), pick the one with the higher scale degree so that
    sharpened / flattened spellings map correctly.  Falls back to C‑major
    spelling when no match exists.
    """
    matches: list[PitchClass] = []
    for pc in parent_key.scale:
        if pc.semitone == semitone:
            # letter name (e.g. "FB" → F♭, "FCB" → F♯)
            base_note: str = pc.name[0]         # e.g. "F" or "B"
            suffix: str  = pc.name[1:].upper()  # e.g. "S" (sharp) or "BB" (flat)
            matches.append(PitchClass(semitone, base_note + suffix))

    if not matches:
        fallback: PitchClass = PitchClass.from_semitone(semitone)
        return PitchClass(semitone, fallback.name.upper())  # type: ignore[union-attr]

    best: PitchClass = max(matches)                     # highest index → sharpest spelling
    return PitchClass(semitone, best.name)


# ── ChordQuality ───────────────────────────────────────────────────────────

class ChordQuality(enum.Enum):
    """Built-in triad and seventh-chord quality: step pattern in semitones."""

    major = ("major", [0, 4, 7], "I")         # C E G
    minor = ("minor", [0, 3, 7], "iii")        # C Eb G
    diminished = ("diminished", [0, 3, 6], "viio")  # C Eb F#
    augmented = ("augmented", [0, 4, 8], "#I")       # C E# G
    dominant_seventh = ("dominant 7th", [0, 4, 7, 10], "V7")
    major_seventh = ("major 7th", [0, 4, 7, 11], "IM7")
    minor_seventh = ("minor 7th", [0, 3, 7, 10], "ii7")

    def __init__(self, name: str, semitones: list[int], roman: str) -> None:
        self._name: str = name
        self._semitones: list[int] = semitones
        self._roman: str = roman

    @property
    def semitones(self) -> list[int]:
        """Semitone distances from root for each chord tone (0-indexed)."""
        return self._semitones

    def pitches_from_root(self, root: PitchClass, parent_key: Key | None = None) -> list[PitchClass]:  # type: ignore[name-defined]
        """Build the chord's pitch classes starting from *root*.

        If *parent_key* is provided, resolve enharmonic spelling using that
        key's diatonic degrees rather than collapsing to a fixed chromatic list.
        """
        if parent_key is None:
            # No context — raw semitone addition (unchanged behaviour).
            return [root + s for s in self._semitones]  # type: ignore[misc]

        pitch_classes: list[PitchClass] = []
        for raw_offset in self._semitones:
            target_semitone: int = (root.semitone + raw_offset) % 12
            pitch_classes.append(_resolve_pitch_class_from_semitone(target_semitone, parent_key))

        return pitch_classes


# ── Chord ──────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Chord:
    """A named chord: quality + root (PitchesClass at a scale degree).

    Can optionally bind to a key so we can *name* each tone by degree and
    *transpose* the whole thing within that key.
    
    Examples:
        >>> from pkmusic.theory.key import Key
        >>> c = Chord.from_degree(ChordDegree(Key.from_str("C major"), 1), ChordQuality.major)
        >>> str(c)
        'C major'
    """

    quality: ChordQuality
    root_pc: PitchClass
    key: Key | None = field(default=None, compare=False)
    _degree_label: str = field(default="", repr=False)  # e.g. "I", "V" for named chords
    
    @classmethod
    def from_degree(
        cls,
        degree: ChordDegree,
        quality: ChordQuality,
    ) -> "Chord":
        """Build a chord whose root is the given scale *degree*."""
        return cls(
            quality=quality,
            root_pc=PitchClass.from_semitone(semitone=degree.semitone),  # type: ignore[arg-type]
            key=degree.key,
            _degree_label=degree.roman,
        )
    
    @classmethod
    def from_pitch_class(
        cls,
        pitch_class: PitchClass,
        quality: ChordQuality,
    ) -> "Chord":
        """Build a chord rooted at *pitch_class* (no parent key)."""
        return cls(quality=quality, root_pc=pitch_class)
    
    @property
    def semitone(self) -> int:
        """Root semitone offset (relative to C = 0)."""
        return self.root_pc.semitone
    
    @property
    def name(self) -> str:
        return f"{self.root_pc.name} {self.quality._name}"
    
    @property
    def pitches(self) -> tuple[PitchClass, ...]:
        """All chord pitch-classes as a tuple (enharmonically resolved via parent key)."""
        return tuple(self.quality.pitches_from_root(root=self.root_pc, parent_key=self.key))  # type: ignore[misc]

    def transpose_by(self, interval: Interval | int) -> "Chord":
        """Return a new chord shifted by *interval* (chromatic transposition)."""
        steps = int(interval) if isinstance(interval, Interval) else interval
        return Chord(
            quality=self.quality,
            root_pc=PitchClass.from_semitone(self.semitone + steps),  # type: ignore[arg-type]
            key=self.key,
        )

    def transpose_by_key(self, new_root: "Key") -> "Chord":
        """Re-root this chord into a new key while keeping its degree label.
        
        For example, a 'V' chord in C major (G) transposed to D major becomes A.
        """
        if self.key is None:
            raise ValueError("Chord unbound to a parent Key; can't transpose by degree.")
        
        # Calculate the interval from old root to the new key's tonic (degree I)
        old_tonic_semitone = self.key.root.semitone
        new_tonic_semitone = new_root.root.semitone
        
        semitone_shift = new_tonic_semitone - old_tonic_semitone
        if semitone_shift < 0:
            semitone_shift += 12
        
        return Chord(
            quality=self.quality,
            root_pc=PitchClass.from_semitone(self.semitone + semitone_shift),  # type: ignore[arg-type]
            key=new_root,   # now bound to the new key for context-aware spelling
        )

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Chord):
            return (self.quality == other.quality and  # type: ignore[misc]
                    self.root_pc == other.root_pc and  # type: ignore[unreachable]
                    self.key == other.key)
        return NotImplemented
    
    def __hash__(self) -> int:
        return hash((self.quality, self.root_pc, self.key))  # type: ignore[name-defined]
    
    def __repr__(self) -> str:
        return (f"Chord({self.quality._name}, {self.name!r})")  # type: ignore[misc]
    
    def __str__(self) -> str:
        return self.name


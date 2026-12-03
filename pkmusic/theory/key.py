"""Diatonic keys, modes, and scale construction.

A **Key** anchors all diatonic pitch classes to semitone offsets from C (the
Tonic).  A **Mode** defines the step pattern that generates a scale — major
Ionian, natural minor Aeolian, Dorian, Phrygian, Lydian, Mixolydian, or
Locrian.

Transposition works at two levels:
1. *Chromatic* — relocate every pitch by an interval (the "concert key" move).
2. *Modal*   — reinterpret the same degrees in a different mode while keeping
   the chromatic root fixed.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from pkmusic.theory.pitch_class import PitchClass, _NAME_TO_SEMITONE, _NAME_TO_DEGREE
from pkmusic.theory.interval import Interval


# Step patterns for each mode (W=whole tone, H=half tone) expressed in semitones
_MODE_PATTERNS: dict[str, list[int]] = {
    "major":       [2, 2, 1, 2, 2, 2, 1],   # Ionian
    "ionian":      [2, 2, 1, 2, 2, 2, 1],
    "minor":       [2, 1, 2, 2, 2, 1, 2],   # Aeolian
    "aeolian":     [2, 1, 2, 2, 2, 1, 2],
    "dorian":      [2, 1, 2, 2, 2, 1, 2],   # same steps as minor, starting on degree II
    "phrygian":    [1, 2, 2, 2, 1, 2, 2],
    "lydian":      [2, 2, 2, 1, 2, 2, 1],
    "mixolydian":  [2, 2, 1, 2, 2, 1, 2],
    "locrian":     [1, 2, 2, 1, 2, 2, 2],
}


class Mode(enum.Enum):
    """Diatonic mode / scale type.

    Each member carries its **interval pattern** (semitone steps between
    consecutive degrees) and the degree size (number of distinct letter names).
    """

    major = ([2, 2, 1, 2, 2, 2, 1], 7, "Ionian")
    ionian = ([2, 2, 1, 2, 2, 2, 1], 7, "Ionian")
    minor = ([2, 1, 2, 2, 2, 1, 2], 7, "Aeolian")
    aeolian = ([2, 1, 2, 2, 2, 1, 2], 7, "Aeolian")
    dorian = ([2, 1, 2, 2, 2, 1, 2], 7, "Dorian")
    phrygian = ([1, 2, 2, 2, 1, 2, 2], 7, "Phrygian")
    lydian = ([2, 2, 2, 1, 2, 2, 1], 7, "Lydian")
    mixolydian = ([2, 2, 1, 2, 2, 1, 2], 7, "Mixolydian")
    locrian = ([1, 2, 2, 1, 2, 2, 2], 7, "Locrian")

    def __init__(self, steps: list[int], degrees: int, alias: str) -> None:
        self.steps: list[int] = steps
        self.degrees: int = degrees
        self.alias: str = alias

    @classmethod
    def from_str(cls, label: str) -> "Mode":
        """Look up by name (case-insensitive)."""
        try:
            return cls[label.lower()]
        except KeyError as exc:
            raise ValueError(f"Unknown mode: {label!r}") from exc

    @property
    def short_alias(self) -> str:
        """Canonical one-word name (major or minor)."""
        if self.alias == "Aeolian":
            return "minor"
        if self.alias in ("Ionian",):
            return "major"
        return self.alias


# ── Key ────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Key:
    """A diatonic key = root (PitchesClass) + Mode.

    The **root** is the chromatic position of degree I (tonic); the mode
    fixes each remaining degree's offset from that tonic in semitones.
    """

    root: PitchClass
    mode: Mode = field(default=Mode.major)

    @classmethod
    def from_str(cls, label: str) -> "Key":
        """Parse ``"C major"``, ``"D♭ minor"``, etc.

        Accepts any spelling that :class:`PitchClass` recognises followed by
        a mode name (case-insensitive).
        """
        parts = label.strip().split()
        if len(parts) != 2:
            raise ValueError(f"Expected 'note mode', got {label!r}")
        root = PitchClass.from_name(parts[0])
        return cls(root, Mode.from_str(parts[1]))

    @property
    def degree_offsets(self) -> list[int]:
        """Cumulative diatonic intervals of each scale degree from the tonic."""
        offsets: list[int] = [0]  # degree I is the root itself
        prev_semitone: int = 0
        for step in self.mode.steps:
            prev_semitone += step
            offsets.append(prev_semitone)
        return offsets

    @property
    def scale(self) -> tuple[PitchClass, ...]:
        """The seven diatonic pitch classes (C major ⇒ (C, D, E, F, G, A, B))."""
        base: int = self.root.semitone
        # Letter-name cycle starting from root (each degree gets one distinct letter).
        alphabet = "CDEFGAB"
        raw_offsets = self.degree_offsets[:-1]
        result: list[PitchClass] = []

        # Reverse index: semitone → ordered list of valid spellings.
        _rev: dict[int, list[str]] = {}
        for _name in _NAME_TO_SEMITONE:  
            _semi = _NAME_TO_SEMITONE[_name]
            display = _name[0].upper() + _name[1:] if len(_name) > 1 else _name.upper()
            _rev.setdefault(_semi, []).append(display)

        for i, o in enumerate(raw_offsets):
            root_letter_index = _NAME_TO_DEGREE[self.root.name[0].lower()]
            letter = alphabet[(root_letter_index + i) % 7]
            target = (base + o) % 12
            # Pick spelling matching this semitone and the correct diatonic letter.
            match: list[str] = _rev.get(target, [])
            candidates = [s for s in match if s.startswith(letter)]
            if not candidates:
                # Same semitone exists but no exact-starting-letter match — fall back
                # to PitchClass's default (flat-heavy) spelling.
                pc = PitchClass.from_semitone(target)
                result.append(pc)
            else:
                result.append(PitchClass(target, candidates[0]))

        return tuple(result)

    @property
    def scale_semitones(self) -> list[int]:
        """Semitone values of the diatonic scale relative to C."""
        base: int = self.root.semitone
        offsets: list[int] = [0]
        prev_semitone: int = base
        for step in self.mode.steps:
            prev_semitone += step
            offsets.append(prev_semitone)
        return [(base + o) % 12 for o in offsets[:-1]]

    def degree(self, index: int) -> PitchClass:
        """Return pitch class of *degree* (1‑based; I = 1)."""
        if not 1 <= index <= 7:
            raise ValueError(f"Degree must be 1–7, got {index}")
        return self.scale[index - 1]

    def degree_semitone(self, index: int) -> int:
        """Pure semitone value (relative to C) of scale *degree*."""
        if not 1 <= index <= 7:
            raise ValueError(f"Degree must be 1–7, got {index}")
        base: int = self.root.semitone
        offsets: list[int] = [0]
        prev_semitone: int = base
        for step in self.mode.steps:
            prev_semitone += step
            offsets.append(prev_semitone)
        return (base + offsets[index - 1]) % 12

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Key):
            return self.root == other.root and self.mode is other.mode
        return NotImplemented

    def __hash__(self) -> int:
        return hash((self.root, self.mode))

    @property
    def name(self) -> str:
        """Human‑readable key name (e.g. ``"C major"``)."""
        return f"{self.root.name} {self.mode.short_alias}"


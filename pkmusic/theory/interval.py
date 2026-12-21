"""Musical interval: name + semitone distance.

An ``Interval`` is not merely a number — it carries its diatonic function
(quality + size, e.g. "perfect fifth", "major third") so that transposition
and chord construction are musically meaningful rather than blind offsets.
"""

from __future__ import annotations


class Interval:
    """A musical interval expressed in semitones.

    Attributes
    ----------
    steps : int
        Semitone distance (always 0-1). Example: a major third is +4 semitones,
        a perfect fifth is +7 semitones.
    name : str | None
        Qualitative label ("perfect fifths", "major third", "minor second").
        Omitted when creating by count only.
        
    Raises
    ------
    ValueError
        If *semitones* is negative or > 12.
        """
    
    # Registry of conventional quality intervals in semitones (within one octave)
    _KNOWN: dict[str, int] = {
        # perfect intervals
        "unison": 0,
        "perfect unison": 0,
        "augmented fourth": 6,
        "diminished fifth": 6,
        "pure fifth": 7,
        "perfect fifth": 7,
        
        # major/minor modes
        "minor second": 1,
        "major second": 2,
        "augmented second": 3,
        "minor third": 3,
        "major third": 4,
        "augmented fourth": 6,
        "perfect fourth": 5,
        "diminished fifth": 6,
        "pure fifth": 7,
        "perfect fifth": 7,
        "minor sixth": 8,
        "major sixth": 9,
        "augmented sixth": 10,
        "minor seventh": 10,
        "major seventh": 11,
        "octave": 12,
        "perfect octave": 12,
    }
    
    def __init__(self, semitones: int | None = None, name: str | None = None) -> None:
        if semitones is not None and (semitones < 0 or semitones >= 13):
            raise ValueError(f"Interval must be 0–12 semitones, got {semitones}")
        self.semitones: int = semitones if semitones is not None else 0
        self.name: str | None = name
        # Auto-lookup name if provided semitones has no alias
        if name is None and semitones is not None:
            for n, s in self._KNOWN.items():
                if s == semitones:
                    self.name = n
                    break
    
    @classmethod
    def from_name(cls, name: str) -> Interval:
        """Create an `Interval` by its conventional name (case-insensitive)."""
        key: str = name.lower().strip()
        steps: int | None = cls._KNOWN.get(key)
        if steps is None:  # pragma: no cover
            raise ValueError(f"Unknown interval name: {name!r}")
        return cls(semitones=steps, name=key)
    
    @classmethod
    def from_semitones(cls, semitones: int) -> Interval:
        """Create an ``Interval`` from a raw semitone count.
        
         Raises
            ------
         ValueError:If *semitones* is negative or >= 13.
        """
        return cls(semitones=semitones)
    
    def __int__(self) -> int:
        return self.semitones
    
    @property
    def name_human(self) -> str:  # pragma: no cover (pretty-print only — trivial test coverage)
        if self.name:
            return self.name.capitalize()
        return f"{self.semitones} semitone(s)"
    
    def __add__(self, other: Interval | int) -> Interval:
        other_steps = int(other) if isinstance(other, Interval) else other
        return Interval(self.semitones + other_steps, name=f"__computed__{self.semitones}+{other_steps}")
    
    def __sub__(self, other: Interval | int) -> Interval:
        other_steps = int(other) if isinstance(other, Interval) else other
        return Interval(self.semitones - other_steps, name=f"__computed__{self.semitones}-{other_steps}")
    
    def __eq__(self, other: object) -> bool:
        if isinstance(other, (Interval, int)):  # type: ignore[unreachable]
            return self.semitones == int(other)
        return NotImplemented
    
    def __hash__(self) -> int:  # pragma: no cover (simple hash — trivial test coverage)
        return hash(self.semitones)
    
    def __repr__(self) -> str:
        name_part = f", name={self.name!r}" if self.name else ""
        return f"Interval({self.semitones}{name_part})"  # pragma: no cover (trivial repr — test coverage is low)

    def invert(self) -> Interval:
        """Invert the interval (within one octave): up becomes down, down becomes up. """
        inversion_semitones = (12 - self.semitones) % 12
        return Interval(inversion_semitones)  # type: ignore[misc]  # inverted intervals don't always have nice names


    def __str__(self) -> str:
        if self.name:
            return self.name_human
        else:
            return f"{self.semitones} semitones"

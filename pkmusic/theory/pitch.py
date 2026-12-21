"""Concrete pitch: a PitchClass fixed at an octave with MIDI/speaker frequency."""

from __future__ import annotations

from pkmusic.theory.pitch_class import PitchClass


class Pitch:
    """A specific note: pitch class + octave.

    Octave numbering follows ``octave = midi // 12 - 4`` (i.e. MIDI 60 is
    ``C1``, MIDI 48 is ``C0``).

    Examples
        >>> c4 = Pitch(semitone=60)  # MIDI 60
        >>> str(c4)
        'C1'
        >>> c4.semitone
        60
    """

    __slots__ = ("_sem", "_class")

    def __init__(self, semitone: PitchClass | int, octave: int = 0) -> None:
        if isinstance(semitone, PitchClass):
            self._class: PitchClass = semitone
            self._sem: int = semitone.semitone + (octave + 4) * 12
        else:
            self._sem = semitone + octave * 12
            pc_idx = ((self._sem % 12) + 12) % 12
            note_names = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
            self._class = PitchClass(pc_idx, note_names[pc_idx])

    @property
    def semitone(self) -> int:
        return self._sem

    @property
    def pitch_class(self) -> PitchClass:
        return self._class

    @property
    def octave(self) -> int:
        return (self._sem // 12) - 4

    # frequency in Hz assuming equal temperament with A4=440Hz
    @property
    def frequency(self) -> float:
        a4 = PitchClass.from_semitone(69)
        a4_freq = 440.0
        return a4_freq * (2 ** ((self._sem - 69) / 12))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Pitch):
            return self._sem == other._sem
        return NotImplemented

    def __lt__(self, other: object) -> bool:
        if isinstance(other, Pitch):
            return self._sem < other._sem
        if isinstance(other, int):
            return self._sem < other
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self._sem)

    def __repr__(self) -> str:
        return f"Pitch(semitone={self._sem}, {self._class.name}{self.octave})"  # type: ignore[name-defined]

    def __str__(self) -> str:
        return f"{self._class.name}{self.octave}"


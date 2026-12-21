"""Tests for pkmusic.theory.chord."""

import pytest

from pkmusic.theory.chord import Chord, ChordQuality
from pkmusic.theory.chord_degree import ChordDegree
from pkmusic.theory.interval import Interval
from pkmusic.theory.key import Key
from pkmusic.theory.pitch_class import PitchClass


C_MAJOR = Key.from_str("C major")
D_MAJOR = Key.from_str("D major")


class TestChordQuality:
    @pytest.mark.parametrize("quality,semitones", [
        (ChordQuality.major, [0, 4, 7]),
        (ChordQuality.minor, [0, 3, 7]),
        (ChordQuality.diminished, [0, 3, 6]),
        (ChordQuality.augmented, [0, 4, 8]),
        (ChordQuality.dominant_seventh, [0, 4, 7, 10]),
        (ChordQuality.major_seventh, [0, 4, 7, 11]),
        (ChordQuality.minor_seventh, [0, 3, 7, 10]),
    ])
    def test_semitone_patterns(self, quality, semitones):
        assert quality.semitones == semitones

    @pytest.mark.parametrize("quality,expected", [
        (ChordQuality.major, ["C", "E", "G"]),
        (ChordQuality.minor, ["A", "C", "E"]),
        (ChordQuality.diminished, ["B", "D", "F"]),
        (ChordQuality.augmented, ["C", "E", "G#"]),
        (ChordQuality.dominant_seventh, ["G", "B", "D", "F"]),
        (ChordQuality.major_seventh, ["C", "E", "G", "B"]),
        (ChordQuality.minor_seventh, ["D", "F", "A", "C"]),
    ])
    def test_pitches_from_root_without_key(self, quality, expected):
        root = PitchClass.from_name(expected[0])
        pitches = quality.pitches_from_root(root)
        assert [pc.semitone for pc in pitches] == [
            PitchClass.from_name(n).semitone for n in expected
        ]

    def test_pitches_from_root_wraps(self):
        # B diminished: B D F — wraps past the octave
        pitches = ChordQuality.diminished.pitches_from_root(PitchClass.from_name("B"))
        assert [pc.semitone for pc in pitches] == [11, 2, 5]


class TestChordConstruction:
    def test_from_pitch_class(self):
        c = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        assert c.quality is ChordQuality.major
        assert c.root_pc.semitone == 0
        assert c.semitone == 0
        assert c.key is None
        assert c.name == "C major"
        assert str(c) == "C major"

    def test_from_degree(self):
        v = Chord.from_degree(ChordDegree(C_MAJOR, 5), ChordQuality.major)
        assert v.root_pc.name == "G"
        assert v.key == C_MAJOR
        assert v.name == "G major"

    def test_name_includes_quality(self):
        c = Chord.from_pitch_class(PitchClass.from_name("Bb"), ChordQuality.dominant_seventh)
        assert c.name == "Bb dominant 7th"

    def test_repr(self):
        c = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        assert repr(c) == "Chord(major, 'C major')"


class TestChordPitches:
    def test_unbound_chord_uses_chromatic_spelling(self):
        c = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        assert [pc.name for pc in c.pitches] == ["C", "E", "G"]

    def test_key_bound_chord_uses_diatonic_spelling(self):
        v7 = Chord.from_degree(ChordDegree(C_MAJOR, 5), ChordQuality.dominant_seventh)
        assert [pc.name for pc in v7.pitches] == ["G", "B", "D", "F"]

    def test_key_bound_spelling_in_sharp_key(self):
        # V7 of G major is D7 = D F# A C — F# (not Gb) thanks to the parent key
        d7 = Chord.from_degree(ChordDegree(Key.from_str("G major"), 5),
                               ChordQuality.dominant_seventh)
        assert [pc.name for pc in d7.pitches] == ["D", "F#", "A", "C"]

    def test_pitches_is_a_tuple(self):
        c = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.minor)
        assert isinstance(c.pitches, tuple)
        assert len(c.pitches) == 3

    @pytest.mark.parametrize("quality", list(ChordQuality))
    def test_all_qualities_build_from_any_root(self, quality):
        c = Chord.from_pitch_class(PitchClass.from_semitone(11), quality)
        assert len(c.pitches) == len(quality.semitones)


class TestChordTranspose:
    def test_transpose_by_int(self):
        c = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        t = c.transpose_by(2)
        assert t.root_pc.name == "D"
        assert t.quality is ChordQuality.major

    def test_transpose_by_interval(self):
        c = Chord.from_pitch_class(PitchClass.from_name("B"), ChordQuality.minor)
        t = c.transpose_by(Interval(1))
        assert t.semitone == 0  # B + 1 wraps to C

    def test_transpose_wraps_mod_12(self):
        c = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        assert c.transpose_by(12).semitone == 0
        assert c.transpose_by(-1).semitone == 11

    def test_transpose_preserves_key_binding(self):
        v = Chord.from_degree(ChordDegree(C_MAJOR, 5), ChordQuality.major)
        t = v.transpose_by(2)
        assert t.key == C_MAJOR
        assert t.root_pc.name == "A"

    def test_transpose_by_key_moves_degree_to_new_tonic(self):
        # V of C major (G) re-rooted into D major becomes A (V of D)
        v = Chord.from_degree(ChordDegree(C_MAJOR, 5), ChordQuality.major)
        t = v.transpose_by_key(D_MAJOR)
        assert t.root_pc.name == "A"
        assert t.key == D_MAJOR

    def test_transpose_by_key_wraps_shift(self):
        # V of C major (G) into Ab major: shift = 8 - 0 = 8 → G + 8 = Eb
        v = Chord.from_degree(ChordDegree(C_MAJOR, 5), ChordQuality.major)
        t = v.transpose_by_key(Key.from_str("Ab major"))
        assert t.semitone == 3

    def test_transpose_by_key_unbound_raises(self):
        c = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        with pytest.raises(ValueError, match="parent Key"):
            c.transpose_by_key(D_MAJOR)

    def test_transpose_by_key_to_same_key_is_identity(self):
        v = Chord.from_degree(ChordDegree(C_MAJOR, 5), ChordQuality.major)
        t = v.transpose_by_key(C_MAJOR)
        assert t.root_pc == v.root_pc
        assert t.pitches == v.pitches


class TestChordEquality:
    def test_same_quality_root_and_key_are_equal(self):
        a = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        b = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        assert a == b
        assert hash(a) == hash(b)

    def test_enharmonic_roots_are_equal(self):
        a = Chord.from_pitch_class(PitchClass.from_name("C#"), ChordQuality.minor)
        b = Chord.from_pitch_class(PitchClass.from_name("Db"), ChordQuality.minor)
        assert a == b

    def test_different_quality_not_equal(self):
        a = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        b = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.minor)
        assert a != b

    def test_different_key_not_equal(self):
        a = Chord.from_degree(ChordDegree(C_MAJOR, 5), ChordQuality.major)
        b = Chord.from_degree(ChordDegree(D_MAJOR, 5), ChordQuality.major)
        assert a != b

    def test_eq_with_other_types(self):
        c = Chord.from_pitch_class(PitchClass.from_name("C"), ChordQuality.major)
        assert c != "C major"
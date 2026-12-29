"""nota_yaz.py birim testleri: perde, süre, bağ, tekrar, ölçü denetimi, MIDI'ye gidiş dönüş."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import nota_yaz as ny  # noqa: E402
from midiio import read_midi, write_midi  # noqa: E402


def score(notes, meter="3/4", **kw):
    return {"tempo": 84, "olcu": meter, "izler": [{"ad": "Piano Melody", "legato": 1, "notalar": notes, **kw}]}


class NotaYazTests(unittest.TestCase):
    def test_pitch_names(self):
        self.assertEqual([ny.pitch(p) for p in ("C4", "A4", "Bb3", "F#2", "c-1")], [60, 69, 58, 42, 0])

    def test_notes_rest_chord_velocity(self):
        tr, _, _, bars = ny.build(score("A4:1 -:.5 D4+F4:1.5@80 | v=70 C5:3"))
        self.assertEqual(bars, 2)
        self.assertEqual(tr[0]["notes"], [(0, 480, 69, 64), (720, 720, 62, 80), (720, 720, 65, 80), (1440, 1440, 72, 70)])

    def test_tie_and_repeat(self):
        tr, *_ = ny.build(score("A4:3 | ~:1 G4:2 | %".replace("%", "F4:3 | %")))
        self.assertEqual([n[:3] for n in tr[0]["notes"]], [(0, 1920, 69), (1920, 960, 67), (2880, 1440, 65), (4320, 1440, 65)])

    def test_eighth_meter(self):
        tr, *_ = ny.build(score("A4:3 B4:3", meter="6/8"))
        self.assertEqual([n[0] for n in tr[0]["notes"]], [0, 720])

    def test_errors_name_the_bar(self):
        for bad, word in (("A4:3 | A4:2", "bar 2"), ("H4:3", "H4"), ("~:3", "~"), ("%", "%"), ("A4:0 B4:3", "A4:0"), ("A4:3@200", "200")):
            with self.assertRaises(ny.NotaHatasi) as e:
                ny.build(score(bad))
            self.assertIn(word, str(e.exception))
        two = {"meter": "4/4", "tracks": [{"name": "A", "notes": "A4:4"}, {"name": "B", "notes": "A4:4 | A4:4"}]}
        with self.assertRaises(ny.NotaHatasi):
            ny.build(two)

    def test_unknown_key_and_late_expression(self):
        for kw in ({"velocty": 50}, {"ifade": [[1, 40], [9, 90]]}, {"cc": {"91": 200}}, {"program": 128}):
            with self.assertRaises(ny.NotaHatasi):
                ny.build(score("A4:3", **kw))

    def test_fixed_cc_and_program(self):
        tr, bpm, meter, _ = ny.build(score("A4:3", cc={"91": 0}, program=42))
        out = Path(tempfile.mkdtemp()) / "p.mid"
        write_midi(out, tr, ppq=ny.PPQ, tempo_bpm=bpm, time_sig=meter)
        self.assertIn(b"\xc0\x2a", out.read_bytes())
        mf = read_midi(out)
        self.assertEqual(mf.programs, {1: 42})
        self.assertEqual(([e[3:] for e in mf.cc_events], [n.pitch for n in mf.notes]), ([(91, 0)], [69]))

    def test_round_trip_channels_and_cc(self):
        s = {"tempo": 90, "meter": "4/4", "tracks": [
            {"name": "Strings", "notes": "C4+E4+G4:4 | %", "expression": [[1, 40], [2.5, 90]]},
            {"name": "Piano", "notes": "C3:4 | %", "pedal": True}, {"name": "Drums", "notes": "C2:4 | %"}]}
        tr, bpm, meter, _ = ny.build(s)
        self.assertEqual([t["channel"] for t in tr], [0, 1, 9])
        out = Path(tempfile.mkdtemp()) / "x.mid"
        write_midi(out, tr, ppq=ny.PPQ, tempo_bpm=bpm, time_sig=meter)
        mf = read_midi(out)
        self.assertEqual(len(mf.notes), 10)
        cc11 = [e[4] for e in mf.cc_events if e[3] == 11]
        self.assertEqual((cc11[0], cc11[-1]), (40, 90))


if __name__ == "__main__":
    unittest.main()

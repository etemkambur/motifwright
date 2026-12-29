"""tools/melody_metrics.py birim testleri (Faz 1.1)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
KB = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import intent_to_midi as itm  # noqa: E402
import melody_metrics as mm  # noqa: E402
from midiio import Note, write_midi  # noqa: E402

PPQ = 480


def _seq_notes(pitches, step_beats=1.0, gap_after=None):
    gap_after = gap_after or {}
    out = []
    t = 0
    dur = int(round(step_beats * PPQ * 0.9))
    step = int(round(step_beats * PPQ))
    for i, p in enumerate(pitches):
        out.append(Note(track=1, channel=0, pitch=p, start=t, end=t + dur, velocity=80))
        t += step + int(round(gap_after.get(i, 0.0) * PPQ))
    return out


class MelodyMetricsTests(unittest.TestCase):
    def test_arch_contour_and_stepwise(self):
        # C4 -> D4 -> Eb4 -> F4 -> G4 -> F4 -> Eb4 -> D4 -> C4 (simetrik kemer)
        pitches = [60, 62, 63, 65, 67, 65, 63, 62, 60]
        rep = mm.analyze_melody_notes(_seq_notes(pitches), ppq=PPQ)
        self.assertEqual(rep["contour"]["huron_class"], "convex_arch")
        self.assertEqual(rep["contour"]["climax_pitch"], 67)
        self.assertAlmostEqual(rep["contour"]["climax_pos_ratio"], 0.5, places=3)
        self.assertAlmostEqual(rep["intervals"]["stepwise_ratio"], 1.0, places=3)
        self.assertEqual(rep["range_semitones"], 7)

    def test_post_skip_reversal_gap_fill(self):
        # İki sıçrama: +7 ardından -2 (ters dönüş), -5 ardından +2 (ters dönüş) => %100
        pitches = [60, 67, 65, 60, 62, 63]
        rep = mm.analyze_melody_notes(_seq_notes(pitches), ppq=PPQ)
        self.assertAlmostEqual(rep["intervals"]["post_skip_reversal_ratio"], 1.0, places=3)

    def test_flat_contour_and_zero_entropy_flagged(self):
        pitches = [60] * 14
        rep = mm.analyze_melody_notes(_seq_notes(pitches), ppq=PPQ)
        self.assertEqual(rep["intervals"]["interval_entropy_bits"], 0.0)
        self.assertTrue(any("FLAT_CONTOUR" in w for w in rep["warnings"]))
        self.assertTrue(any("EXCESS_REPEATED_PITCH" in w for w in rep["warnings"]))

    def test_repetition_and_phrase_segmentation(self):
        # Aynı 4 notalık motif iki kez, arada 1.5 vuruşluk es
        pitches = [60, 62, 63, 67, 60, 62, 63, 67]
        notes = _seq_notes(pitches, step_beats=1.0, gap_after={3: 1.5})
        rep = mm.analyze_melody_notes(notes, ppq=PPQ, rest_beats=0.5)
        self.assertEqual(rep["phrases"]["count"], 2)
        self.assertGreater(rep["repetition"]["interval_3gram_repetition"], 0.15)
        self.assertGreater(rep["phrases"]["rest_ratio"], 0.1)

    def test_cli_and_template_midi(self):
        tmp = Path(tempfile.mkdtemp())
        mid = tmp / "tpl.mid"
        js = tmp / "metrics.json"
        itm.render_intent_to_midi(KB / "intents" / "_TEMPLATE.json", mid, allow_skeleton=True)
        r = subprocess.run(
            [sys.executable, str(TOOLS / "melody_metrics.py"), str(mid), "--track", "Piano", "--json", str(js)],
            capture_output=True,
            text=True, encoding='utf-8',
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(js.read_text(encoding="utf-8"))
        self.assertEqual(data["track_name"], "Piano")
        self.assertGreater(data["note_count"], 30)
        self.assertIn("huron_class", data["contour"])


if __name__ == "__main__":
    unittest.main()

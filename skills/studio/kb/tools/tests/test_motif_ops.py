"""tools/motif_ops.py ve motifs/*.json kütüphanesi birim testleri (Faz 1.2)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
KB = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import motif_ops as mo  # noqa: E402


class MotifOpsTests(unittest.TestCase):
    def setUp(self):
        self.base = {
            "id": "m_test",
            "ritim_iskeleti": [1.0, 0.5, 0.5, 2.0],
            "aralik_profili": [2, 1, -5],
            "kontur": "yükselen-düşen",
            "operatorler_uygulanmis": [],
            "guvenilirlik": "teorik",
        }

    def test_inversion_involution(self):
        inv = mo.inversion(self.base)
        self.assertEqual(inv["aralik_profili"], [-2, -1, 5])
        self.assertEqual(mo.inversion(inv)["aralik_profili"], self.base["aralik_profili"])

    def test_retrograde_reverses_exact_pitches(self):
        orig_p = mo.realize_pitches(self.base, start_pitch=60)  # [60, 62, 63, 58]
        ret = mo.retrograde(self.base)
        ret_p = mo.realize_pitches(ret, start_pitch=orig_p[-1])  # [58, 63, 62, 60]
        self.assertEqual(ret_p, list(reversed(orig_p)))
        self.assertEqual(ret["ritim_iskeleti"], [2.0, 0.5, 0.5, 1.0])
        # Çift retrograde özgün aralık ve ritme döner
        rr = mo.retrograde(ret)
        self.assertEqual(rr["aralik_profili"], self.base["aralik_profili"])
        self.assertEqual(rr["ritim_iskeleti"], self.base["ritim_iskeleti"])

    def test_augmentation_and_diminution(self):
        aug = mo.augmentation(self.base, factor=2.0)
        self.assertEqual(aug["ritim_iskeleti"], [2.0, 1.0, 1.0, 4.0])
        dim = mo.diminution(aug, factor=0.5)
        self.assertEqual(dim["ritim_iskeleti"], self.base["ritim_iskeleti"])

    def test_sequence_transposes_each_step(self):
        seq = mo.sequence(self.base, steps=3, transpose_semitones=2)
        pitches = mo.realize_pitches(seq, start_pitch=60)
        self.assertEqual(len(pitches), 12)
        self.assertEqual(pitches[0:4], [60, 62, 63, 58])
        self.assertEqual(pitches[4:8], [62, 64, 65, 60])
        self.assertEqual(pitches[8:12], [64, 66, 67, 62])

    def test_fragmentation(self):
        frag = mo.fragmentation(self.base, start_idx=0, length=3, repeat=2)
        pitches = mo.realize_pitches(frag, start_pitch=60)
        self.assertEqual(pitches, [60, 62, 63, 60, 62, 63])
        self.assertEqual(frag["ritim_iskeleti"], [1.0, 0.5, 0.5, 1.0, 0.5, 0.5])

    def test_motifs_library_has_at_least_five_valid_motifs(self):
        files = sorted((KB / "motifs").glob("m*.json"))
        self.assertGreaterEqual(len(files), 5, "motifs/ içinde en az 5 soyut motif bulunmalıdır")
        tmp = Path(tempfile.mkdtemp())
        for f in files:
            m = json.loads(f.read_text(encoding="utf-8"))
            errs = mo.validate_motif(m)
            self.assertEqual(errs, [], f"{f.name} geçersiz: {errs}")
            out_mid = tmp / f"{f.stem}.mid"
            r = subprocess.run(
                [sys.executable, str(TOOLS / "motif_ops.py"), str(f), "--op", "sequence", "--steps", "2", "--out", str(out_mid)],
                capture_output=True,
                text=True, encoding='utf-8',
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            lr = subprocess.run(
                [sys.executable, str(TOOLS / "lint_midi.py"), str(out_mid)],
                capture_output=True,
                text=True, encoding='utf-8',
            )
            self.assertEqual(lr.returncode, 0, f"{f.name} lint hatası:\n{lr.stdout}")


if __name__ == "__main__":
    unittest.main()

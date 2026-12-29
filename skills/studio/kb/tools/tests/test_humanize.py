"""tools/humanize.py birim testleri (Faz 3)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

import humanize  # noqa: E402
from midiio import read_midi, write_midi  # noqa: E402


class TestHumanize(unittest.TestCase):
    def _make_sample_midi(self, path: Path) -> None:
        ppq = 480
        # 1 ölçü hazırlık (pre-roll: bar 1 boş, müzik bar 2 = 1920 tick'ten başlar)
        # 4 ölçü = 16 vuruş, 1/8 notalarla 32 nota (lint_midi >= 16 nota eşiği için)
        mel = [(1920 + i * 240, 200, [60, 62, 63, 67, 65, 63, 62, 60][i % 8], 80) for i in range(24)]
        bas = [(1920 + i * 480, 440, [36, 36, 41, 43][i % 4], 80) for i in range(16)]
        strg = [(1920 + i * 960, 900, [67, 68, 70, 67][i % 4], 76) for i in range(8)]
        write_midi(
            path,
            [
                {"name": "Piano", "channel": 0, "notes": mel},
                {"name": "Sub Bass", "channel": 1, "notes": bas},
                {"name": "1st Violin", "channel": 2, "notes": strg},
            ],
            ppq=ppq,
            tempo_bpm=92.0,
            time_sig=(4, 4),
        )

    def test_deterministic_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "in.mid"
            o1 = Path(td) / "o1.mid"
            o2 = Path(td) / "o2.mid"
            self._make_sample_midi(src)
            humanize.humanize_file(src, o1, seed=77)
            humanize.humanize_file(src, o2, seed=77)
            self.assertEqual(o1.read_bytes(), o2.read_bytes())

    def test_order_attack_comp_before_laid_back_and_bass_lock(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "in.mid"
            out = Path(td) / "out.mid"
            self._make_sample_midi(src)
            rep = humanize.humanize_file(src, out, seed=12, laid_back_ms=22.0, sigma_ms=6.0)
            p_info = rep["tracks"]["Piano"]
            b_info = rep["tracks"]["Sub Bass"]
            v_info = rep["tracks"]["1st Violin"]
            # Piano: 0 ms comp, ~+22 ms laid-back, sigma > 0
            self.assertEqual(p_info["attack_comp_ms"], 0.0)
            self.assertGreaterEqual(p_info["laid_back_mean_ms"], 15.0)
            self.assertLessEqual(p_info["laid_back_mean_ms"], 35.0)
            self.assertGreater(p_info["laid_back_sigma_ms"], 1.0)
            # Sub Bass: locked near 0 ms
            self.assertTrue(b_info["locked"])
            self.assertLess(abs(b_info["laid_back_mean_ms"]), 3.5)
            # 1st Violin: ÖNCE -125..130 ms atak telafisi, SONRA laid-back -> net negatif kayma + CC1 nefes
            self.assertGreaterEqual(v_info["attack_comp_ms"], 120.0)
            self.assertLess(v_info["total_shift_mean_ms"], -80.0)
            self.assertGreater(v_info["cc_count"], 10)

    def test_lint_stage_humanized_passes(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "in.mid"
            out = Path(td) / "out.mid"
            self._make_sample_midi(src)
            humanize.humanize_file(src, out, seed=5)
            r = subprocess.run(
                [sys.executable, str(TOOLS_DIR / "lint_midi.py"), str(out), "--key", "C minor", "--stage", "humanized"],
                capture_output=True,
                text=True, encoding='utf-8',
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertNotIn("TOO_QUANTIZED", r.stdout)
            self.assertNotIn("FLAT_VELOCITY", r.stdout)

    def test_loop_safe_preserves_seam_and_pizz_monotonicity_clamp(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "loop.mid"
            out = Path(td) / "loop_h.mid"
            notes = [(i * 480, 400, 60 + (i % 4), 124) for i in range(8)]
            write_midi(src, [{"name": "vsco_violin_ens_pizz", "channel": 0, "notes": notes}], ppq=480, tempo_bpm=100.0)
            humanize.humanize_file(src, out, seed=9, loop_safe=True, laid_back_ms=25.0)
            mf = read_midi(out)
            # İlk nota dikişte 0 tick kalmalı; vsco_violin_ens_pizz velocity <= 110 tavanında olmalı
            self.assertEqual(mf.notes[0].start, 0)
            self.assertTrue(all(n.velocity <= 110 for n in mf.notes))


if __name__ == "__main__":
    unittest.main()

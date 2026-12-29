import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.io import wavfile

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import make_loop  # noqa: E402
import measure  # noqa: E402


class TestMakeLoop(unittest.TestCase):
    def _synth_with_reverb_tail(self, sr=48000, loop_s=2.0, tail_s=1.0):
        """Tam periyotlu 220 Hz + 330 Hz akor + loop sonunda sönen eksponansiyel reverb kuyruğu."""
        n_loop = int(loop_s * sr)
        n_tail = int(tail_s * sr)
        n_tot = n_loop + n_tail
        t = np.arange(n_tot) / sr
        # Gövde: 0..loop_s boyunca çalan periyodik akor, sonra kuyruk sönümü
        body_env = np.where(t < loop_s, 1.0, np.exp(-6.0 * (t - loop_s)))
        L = (0.38 * np.sin(2 * np.pi * 220.0 * t) + 0.22 * np.sin(2 * np.pi * 330.0 * t)) * body_env
        R = (0.38 * np.sin(2 * np.pi * 220.0 * t + 0.15) + 0.22 * np.sin(2 * np.pi * 330.0 * t - 0.15)) * body_env
        # Kuyrukta ekstra sönümlü 550 Hz yankı
        tail_ring = np.where(t >= loop_s - 0.2, 0.18 * np.sin(2 * np.pi * 550.0 * t) * np.exp(-4.0 * np.maximum(t - (loop_s - 0.2), 0.0)), 0.0)
        return np.stack([L + tail_ring, R + tail_ring * 0.9], axis=1)

    def test_wrap_tail_overlap_add_and_seam_clean(self):
        sr = 48000
        x = self._synth_with_reverb_tail(sr=sr, loop_s=2.0, tail_s=1.0)
        loop_samples = int(2.0 * sr)
        y = make_loop.wrap_reverb_tail(x, sr, loop_samples, crossfade_ms=3.0, target_tp_db=-1.5)
        self.assertEqual(len(y), loop_samples)
        # Kuyruk başlangıca sarıldığı için ilk 200 ms RMS, ham başlangıçtan büyük olmalı
        rms_raw_head = float(np.sqrt(np.mean(x[: int(0.2 * sr)] ** 2)))
        rms_wrap_head = float(np.sqrt(np.mean(y[: int(0.2 * sr)] ** 2)))
        self.assertGreater(rms_wrap_head, rms_raw_head * 0.95)
        seam = make_loop.check_seam(y, sr)
        self.assertTrue(seam["click_free"], f"Dikiş tıkı tespit edildi: {seam}")
        self.assertLessEqual(measure.true_peak_db(y), -1.45)

    def test_broken_seam_detected_as_click(self):
        sr = 48000
        # Kasıtlı yarım dalga kesintisi: başlangıç +0.6, son -0.6 -> büyük tık
        t = np.linspace(0, 1.0, sr, endpoint=False)
        sig = np.linspace(0.6, -0.6, sr)
        y = np.stack([sig, sig], axis=1)
        seam = make_loop.check_seam(y, sr)
        self.assertFalse(seam["click_free"])
        self.assertGreater(seam["seam_step_abs"], 1.0)

    def test_cli_with_ogg_true_peak_check(self):
        sr = 48000
        x = self._synth_with_reverb_tail(sr=sr, loop_s=2.0, tail_s=0.8)
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "in_tail.wav"
            out = Path(td) / "loop.wav"
            rep = Path(td) / "report.json"
            wavfile.write(str(inp), sr, (np.clip(x, -1, 1) * 32767).astype(np.int16))
            r = subprocess.run(
                [sys.executable, str(TOOLS / "make_loop.py"), str(inp),
                 "--loop-sec", "2.0", "--out", str(out), "--ogg", "--json", str(rep)],
                capture_output=True, text=True, encoding='utf-8',
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            data = json.loads(rep.read_text(encoding="utf-8"))
            self.assertTrue(data["pass"])
            self.assertTrue(data["seam"]["click_free"])
            self.assertIn("true_peak_dbtp", data["ogg_encode"])
            self.assertLessEqual(data["ogg_encode"]["true_peak_dbtp"], -1.0)


if __name__ == "__main__":
    unittest.main()

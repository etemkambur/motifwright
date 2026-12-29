"""measure.py doğrulama: bilinen referans değerlerle."""
import subprocess, sys, tempfile, unittest, json
from pathlib import Path
import numpy as np
from scipy.io import wavfile

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import measure  # noqa: E402

SR = 48000


def write(path, x):
    wavfile.write(str(path), SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))


class MeasureTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.t = np.arange(SR * 12) / SR

    def test_lufs_reference_sine(self):
        # BS.1770/EBU: 997 Hz stereo sinüs, kanal başına -20 dBFS tepe => -20.0 LUFS (iki kanal gücü toplar)
        s = 0.1 * np.sin(2 * np.pi * 997 * self.t)
        p = self.tmp / "s.wav"
        write(p, np.stack([s, s], 1))
        r = measure.analyze(p)
        self.assertAlmostEqual(r["integrated_lufs"], -20.0, delta=0.15)
        self.assertAlmostEqual(r["true_peak_dbtp"], -20.0, delta=0.3)
        self.assertGreater(r["stereo_correlation"], 0.99)

    def test_low_side_energy_detected(self):
        # 80 Hz yalnızca solda => düşük bantta yan enerji yüksek (mono kilidi ihlali)
        L = 0.3 * np.sin(2 * np.pi * 80 * self.t)
        p = self.tmp / "w.wav"
        write(p, np.stack([L, 0 * L], 1))
        r = measure.analyze(p)
        self.assertGreater(r["low140_side_to_mid_db"], -3)

    def test_mono_low_passes(self):
        L = 0.3 * np.sin(2 * np.pi * 80 * self.t)
        p = self.tmp / "m.wav"
        write(p, np.stack([L, L], 1))
        r = measure.analyze(p)
        self.assertLess(r["low140_side_to_mid_db"], -40)

    def test_target_fail_on_hot_master(self):
        s = 0.99 * np.sin(2 * np.pi * 1000 * self.t)
        p = self.tmp / "h.wav"
        write(p, np.stack([s, s], 1))
        rc = subprocess.run([sys.executable, str(TOOLS / "measure.py"), str(p)], capture_output=True).returncode
        self.assertEqual(rc, 1)

    def test_hf_ratio(self):
        s = 0.2 * np.sin(2 * np.pi * 6000 * self.t)
        p = self.tmp / "hf.wav"
        write(p, np.stack([s, s], 1))
        r = measure.analyze(p)
        self.assertGreater(r["hf_above_4k_pct"], 90)

    def test_energy_curve(self):
        env = np.where(self.t < 6, 0.05, 0.4)
        s = env * np.sin(2 * np.pi * 440 * self.t)
        p = self.tmp / "e.wav"
        write(p, np.stack([s, s], 1))
        r = measure.analyze(p, bpm=120)   # 1 ölçü = 2 s
        self.assertGreater(r["energy_curve_range_db"], 15)

    def test_v2_detectors_silence_tail_flatness_and_warn_mode(self):
        # 1.5s intro silence + 4s signal + 1.0s mid drop + 3.5s signal + 2.0s fade to silence
        x = np.zeros(len(self.t), dtype=np.float64)
        s1 = (self.t >= 1.5) & (self.t < 5.5)
        s2 = (self.t >= 6.5) & (self.t < 10.0)
        x[s1] = 0.15 * np.sin(2 * np.pi * 300 * self.t[s1])
        x[s2] = 0.15 * np.sin(2 * np.pi * 600 * self.t[s2])
        p = self.tmp / "v2.wav"
        write(p, np.stack([x, x], 1))
        r = measure.analyze(p)
        self.assertGreaterEqual(r["intro_silence_s"], 1.3)
        self.assertLessEqual(r["intro_silence_s"], 1.7)
        self.assertGreaterEqual(r["mid_track_silence_count"], 1)
        self.assertLessEqual(r["outro_tail_s"], 3.0)
        self.assertIn("ambient_evolution", r)
        # Sezgisel hedef WARN olmalı, FAIL değil
        verdicts = dict((m, st) for m, st, _ in measure.check_targets(r, measure.DEFAULT_TARGETS, "v2_botanic_cosmic"))
        self.assertEqual(verdicts["mid_track_silence_count"], "FAIL")
        self.assertIn(verdicts["band_mid_1k_4k_pct"], ("PASS", "WARN"))


if __name__ == "__main__":
    unittest.main()

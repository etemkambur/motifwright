"""librosa gerektirmeyen saf-numpy kısımların testi (tonalite, akor eşleştirme, benzerlik)."""
import sys, unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import analyze_reference as ar  # noqa: E402  (librosa içe aktarımı fonksiyon içinde, güvenli)
import similarity as sim  # noqa: E402


class PureTests(unittest.TestCase):
    def test_key_estimation(self):
        prof = np.roll(ar.MIN, 0)          # C minor profili
        k = ar.estimate_key(prof)
        self.assertEqual((k["tonic"], k["mode"]), ("C", "minor"))
        k2 = ar.estimate_key(np.roll(ar.MAJ, 7))
        self.assertEqual((k2["tonic"], k2["mode"]), ("G", "major"))

    def test_chord_templates(self):
        cb = np.zeros((12, 8)); cb[[0, 4, 7], :4] = 1; cb[[9, 0, 4], 4:] = 1   # C | Am
        self.assertEqual(ar.chord_sequence(cb, 4), ["C", "Am"])

    def test_similarity_flags_twins(self):
        a = {"tempo_bpm": 92, "tonalite": {"tonic": "C", "mode": "minor"}, "ortalama_chroma": list(range(1, 13)),
             "bant_yuzde": {"sub": 5, "low": 20, "lowmid": 30, "mid": 30, "high": 12, "air": 3},
             "akor_dongusu_ilk16": ["Cm", "Ab", "Fm", "G"]}
        b = dict(a); b["tempo_bpm"] = 93
        self.assertGreaterEqual(sim.compare(a, b)["skor"], 3)
        c = {"tempo_bpm": 140, "tonalite": {"tonic": "F#", "mode": "major"}, "ortalama_chroma": list(range(12, 0, -1)),
             "bant_yuzde": {"sub": 20, "low": 10, "lowmid": 10, "mid": 10, "high": 30, "air": 20},
             "akor_dongusu_ilk16": ["D", "A", "Bm"]}
        self.assertLess(sim.compare(a, c)["skor"], 3)


if __name__ == "__main__":
    unittest.main()

import json, sys, tempfile, unittest
from pathlib import Path
import numpy as np
from scipy.io import wavfile

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import lab_scan_sfz as sc  # noqa: E402
import lab_analyze_notes as an  # noqa: E402

SR = 44100


class LabTests(unittest.TestCase):
    def test_sfz_scan_finds_layers_and_missing(self):
        d = Path(tempfile.mkdtemp())
        (d / "samples").mkdir()
        (d / "samples" / "a.wav").write_bytes(b"x")
        (d / "p.sfz").write_text(
            '<control>\ndefault_path=samples/\n<group> ampeg_attack=0.02\n'
            '<region> sample=a.wav lokey=36 hikey=48 lovel=0 hivel=63\n'
            '<region> sample=missing.wav lokey=36 hikey=48 lovel=64 hivel=127\n', encoding="utf-8")
        res = sc.scan(d)["dosyalar"][0]
        self.assertEqual(res["bolge_sayisi"], 2)
        self.assertEqual(res["velocity_katman_sayisi"], 2)
        self.assertEqual(res["eksik_ornek_sayisi"], 1)
        self.assertEqual(res["tus_araligi"], [36, 48])

    def test_sfz_global_preserves_control_and_define_include(self):
        d = Path(tempfile.mkdtemp())
        (d / "samples").mkdir()
        (d / "data").mkdir()
        (d / "samples" / "n.flac").write_bytes(b"x")
        (d / "data" / "pp.txt").write_text("<region> lokey=60 hikey=60 sample=n.$EXT\n", encoding="utf-8")
        (d / "p.sfz").write_text(
            '#define $EXT flac\n#define $DIR data\n'
            '<control>\ndefault_path=samples/\n'
            '<global>\nampeg_attack=0.005\n'
            '<group>\nlovel=1\nhivel=40\n#include "$DIR/pp.txt"\n', encoding="utf-8")
        res = sc.scan(d)["dosyalar"][0]
        self.assertEqual(res["bolge_sayisi"], 1)
        self.assertEqual(res["eksik_ornek_sayisi"], 0)
        self.assertEqual(res["velocity_katmanlari"], ["1-40"])
        self.assertEqual(res["ampeg_attack_sn_min_max"], [0.005, 0.005])

    def test_note_names(self):
        self.assertEqual(sc.note_num("c4"), 60)
        self.assertEqual(sc.note_num("a#3"), 58)

    def test_velocity_table_and_onset(self):
        d = Path(tempfile.mkdtemp())
        for vel, amp in ((32, 0.05), (64, 0.2), (112, 0.7)):
            x = np.zeros(SR)
            start = int(0.03 * SR)          # 30 ms gecikme
            t = np.arange(SR - start) / SR
            x[start:] = amp * np.sin(2 * np.pi * 440 * t) * np.exp(-3 * t)
            wavfile.write(str(d / f"inst_v{vel:03d}.wav"), SR, (x * 32767).astype(np.int16))
        out = d / "t.json"
        an.main(str(d), str(out), -40.0)
        res = json.loads(out.read_text(encoding="utf-8"))["enstrumanlar"]["inst"]
        self.assertTrue(res["velocity_monoton_artiyor"])
        self.assertAlmostEqual(res["onset_ms_min_max"][1], 30, delta=3)   # en gürültülü: ~30 ms
        self.assertGreater(res["dinamik_aralik_db"], 15)


if __name__ == "__main__":
    unittest.main()

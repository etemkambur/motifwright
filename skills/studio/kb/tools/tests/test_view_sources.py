import subprocess, sys, tempfile, unittest, json
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from midiio import write_midi  # noqa: E402

PPQ = 480


class ViewTests(unittest.TestCase):
    def test_midi_view_chords_and_roll(self):
        d = Path(tempfile.mkdtemp()); p = d / "a.mid"
        c = [(0, 480, 60, 80), (0, 480, 64, 80), (0, 480, 67, 80), (1920, 480, 57, 80), (1920, 480, 60, 80), (1920, 480, 64, 80)]
        write_midi(p, [{"name": "Piano", "notes": c}], ppq=PPQ, tempo_bpm=100)
        out = subprocess.run([sys.executable, str(TOOLS / "midi_view.py"), str(p), "--roll", "Piano", "--bars", "1-2"],
                             capture_output=True, text=True, encoding='utf-8').stdout
        self.assertIn("C ", out)       # 1. ölçü C majör
        self.assertIn("Am", out)       # 2. ölçü A minör
        self.assertIn("█", out)
        self.assertIn("100.0 BPM", out)

    def test_instrument_card_overrides_range(self):
        d = Path(tempfile.mkdtemp()); (d / "i").mkdir()
        (d / "i" / "viola.yaml").write_text("anahtar_kelimeler: [viola]\naralik_pratik: [48, 70]\n", encoding="utf-8")
        p = d / "v.mid"
        write_midi(p, [{"name": "Viola", "notes": [(0, 480, 80, 80)]}], ppq=PPQ)   # yerleşik tabloda geçerli (≤91), kartta geçersiz
        r = subprocess.run([sys.executable, str(TOOLS / "lint_midi.py"), str(p), "--instruments", str(d / "i")],
                           capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 1)
        self.assertIn("RANGE", r.stdout)



if __name__ == "__main__":
    unittest.main()

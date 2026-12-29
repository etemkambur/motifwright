"""Linter testleri: bilerek bozuk MIDI üretir, doğru kodların yakalandığını doğrular.
Çalıştır: python -m unittest discover -s tools/tests -v   (kb klasörünün içinden)"""
import subprocess, sys, tempfile, unittest, json
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from midiio import write_midi, read_midi  # noqa: E402

PPQ = 480


def run_lint(path, *extra):
    out = Path(path).with_suffix(".json")
    p = subprocess.run([sys.executable, str(TOOLS / "lint_midi.py"), str(path), "--json", str(out), *extra],
                       capture_output=True, text=True, encoding='utf-8')
    return p.returncode, json.loads(out.read_text(encoding="utf-8"))


def codes(rep):
    return {i["code"] for i in rep["items"]}


class LintTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_roundtrip(self):
        p = self.tmp / "rt.mid"
        write_midi(p, [{"name": "Piano", "notes": [(0, 480, 60, 90), (480, 480, 64, 80)]}], ppq=PPQ)
        mf = read_midi(p)
        self.assertEqual(len(mf.notes), 2)
        self.assertEqual(mf.track_names[1], "Piano")

    def test_time_sig_changes_roundtrip(self):
        p = self.tmp / "ts.mid"
        ts = [(0, 4, 4), (4 * 4 * PPQ, 3, 4), ((4 * 4 + 3) * PPQ, 4, 4)]
        write_midi(
            p,
            [{"name": "Piano", "notes": [(0, 480, 60, 88), (4 * 4 * PPQ, 480, 63, 92)]}],
            ppq=PPQ,
            tempo_bpm=104.0,
            time_sig_changes=ts,
        )
        mf = read_midi(p)
        self.assertEqual(sorted(mf.time_sigs), ts)

    def test_range_error(self):
        p = self.tmp / "r.mid"
        write_midi(p, [{"name": "Viola", "notes": [(0, 480, 100, 80)]}], ppq=PPQ)   # viyola için çok tiz
        rc, rep = run_lint(p)
        self.assertEqual(rc, 1)
        self.assertIn("RANGE", codes(rep))

    def test_piano_span(self):
        p = self.tmp / "s.mid"
        write_midi(p, [{"name": "Piano", "notes": [(0, 480, 40, 80), (0, 480, 41, 80), (0, 480, 62, 80),
                                                   (0, 480, 84, 80)]}], ppq=PPQ)
        # sağ el 62..84 = 22 yarım ses
        rc, rep = run_lint(p)
        self.assertIn("PIANO_SPAN", codes(rep))

    def test_fast_repeat(self):
        p = self.tmp / "f.mid"
        notes = [(i * 40, 30, 60, 80) for i in range(6)]   # 40 tick @120bpm ≈ 41 ms
        write_midi(p, [{"name": "Piano", "notes": notes}], ppq=PPQ)
        _, rep = run_lint(p)
        self.assertIn("FAST_REPEAT", codes(rep))

    def test_out_of_key(self):
        p = self.tmp / "k.mid"
        notes = [(i * 480, 400, 61 + (i % 2), 80 + i) for i in range(20)]  # C# / D: C major dışı ağırlıklı
        write_midi(p, [{"name": "Piano", "notes": notes}], ppq=PPQ)
        _, rep = run_lint(p, "--key", "C major")
        self.assertIn("OUT_OF_KEY", codes(rep))

    def test_parallel_fifths(self):
        p = self.tmp / "p.mid"
        up = [(i * 480, 400, 60 + 2 * i, 80 + i) for i in range(6)]
        up5 = [(s, d, pt - 7, v) for s, d, pt, v in up]
        write_midi(p, [{"name": "Flute", "notes": up}, {"name": "Cello", "notes": up5}], ppq=PPQ)
        _, rep = run_lint(p)
        self.assertIn("PARALLEL", codes(rep))

    def test_flat_velocity(self):
        p = self.tmp / "v.mid"
        notes = [(i * 480, 400, 60 + (i % 5), 90) for i in range(20)]
        write_midi(p, [{"name": "Piano", "notes": notes}], ppq=PPQ)
        _, rep = run_lint(p)
        self.assertIn("FLAT_VELOCITY", codes(rep))

    def test_clean_file_passes(self):
        p = self.tmp / "ok.mid"
        melody = [(i * 480, 420, [60, 62, 64, 65, 67, 65, 64, 62][i % 8], 60 + (i * 7) % 40) for i in range(16)]
        write_midi(p, [{"name": "Flute", "notes": [(s, d, pt + 12, v) for s, d, pt, v in melody]}], ppq=PPQ)
        rc, rep = run_lint(p, "--key", "C major")
        self.assertEqual(rc, 0)
        self.assertEqual(rep["errors"], 0)

    def test_melody_ceiling_applies_only_to_melody_tracks(self):
        p = self.tmp / "mc.mid"
        write_midi(p, [
            {"name": "Piano Melody", "notes": [(0, 480, 81, 70)]},     # A5 > G5(79) -> ERROR
            {"name": "Synth Pad", "notes": [(0, 480, 84, 60)]},        # Pad muaf
            {"name": "Keys Chords", "notes": [(0, 480, 82, 60)]},      # Chords muaf
            {"name": "Sub Bass", "notes": [(0, 480, 45, 70)]},         # Bass muaf
        ], ppq=PPQ)
        rc, rep = run_lint(p)
        self.assertEqual(rc, 1)
        mc_items = [i for i in rep["items"] if i["code"] == "MELODY_CEILING"]
        self.assertEqual(len(mc_items), 1)
        self.assertEqual(mc_items[0]["track"], "Piano Melody")


if __name__ == "__main__":
    unittest.main()

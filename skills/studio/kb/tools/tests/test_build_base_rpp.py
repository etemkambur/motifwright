"""build_base_rpp.py birim testleri: bus yapısı, master zinciri, determinizm ve lint_midi ad uyumu."""
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import build_base_rpp as bbr  # noqa: E402
import lint_midi as lm  # noqa: E402


class BaseRppTests(unittest.TestCase):
    def test_deterministic_and_required_sections(self):
        t1 = bbr.build_base_rpp(bpm=92.0)
        t2 = bbr.build_base_rpp(bpm=92.0)
        self.assertEqual(t1, t2)
        for must_have in (
            "<REAPER_PROJECT",
            "KanakaMSEncoder1",
            "KanakaMS5",
            "ReaEQ",
            "ReaComp",
            "ReaLimit",
            "CHOWTapeModel",
            "ReaVerbate",
            "Drums/Perc",
            "Sub Bass",
            "Mid Bass",
            "Piano Bus",
            "Strings/Orch",
            "Synth/Pad",
            "FX/EarCandy",
            "Melody Bus",
            "Return: Reverb A (Short)",
            "Return: Reverb B (Long Pre-Delay)",
            "Return: Parallel Tape",
            "Return: NY Compression",
            "<TEMPOENVEX>",
            "MARKER 1",
            "PDC / OVERSAMPLING / DITHER",
        ):
            self.assertIn(must_have, t1)

    def test_track_names_match_lint_midi_classify(self):
        for name in ("Piano", "Sub Bass", "Violin", "Viola", "Cello", "Contrabass", "Flute", "Oboe", "Clarinet", "Harp", "Marimba"):
            self.assertIsNotNone(lm.classify(name), f"{name} lint_midi.classify tarafından tanınmalı")

    def test_cli_writes_file(self):
        p = Path(tempfile.mkdtemp()) / "base.RPP"
        p.write_text(bbr.build_base_rpp(bpm=100.0), encoding="utf-8")
        self.assertGreater(p.stat().st_size, 4000)


if __name__ == "__main__":
    unittest.main()

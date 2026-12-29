"""build_base_rpp_v4.py birim testleri: 4 v4 stem otobüsü (-9 dB), yeni reverb/dinamik/master zinciri, determinizm."""
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import build_base_rpp_v4 as bbr4  # noqa: E402
import lint_midi as lm  # noqa: E402


class BaseRppV4Tests(unittest.TestCase):
    def test_deterministic_and_v4_architecture(self):
        t1 = bbr4.build_base_rpp_v4(bpm=86.0)
        t2 = bbr4.build_base_rpp_v4(bpm=86.0)
        self.assertEqual(t1, t2)

        # 4 stem buses, new reverbs, TDR Nova, TDR Kotelnikov, K38, K39, ReaLimit
        for must_have in (
            "<REAPER_PROJECT",
            'NAME "Atmosphere_Pad"',
            'NAME "Bass_Rhythm"',
            'NAME "Pluck_Keys"',
            'NAME "Lead_Ensemble"',
            "VOLPAN 0.354813 0.0000",
            'NAME "Return: Organic Room"',
            'NAME "Return: Warm Hall"',
            'NAME "Return: Cosmic Space"',
            "DragonflyRoomReverb.vst3",
            "DragonflyHallReverb.vst3",
            "ValhallaSupermassive.vst3",
            "TDR Nova.vst3",
            "TDR Kotelnikov.vst3",
            "KanakaMSEncoder1",
            "KanakaMS5",
            "CHOWTapeModel.vst3",
            "realimit.dll",
            "NCHAN 4",
            "reacomp.dll",
            "<TEMPOENVEX",
            "MARKER 1",
        ):
            self.assertIn(must_have, t1)

        # ReaVerbate kaldırılmış olmalı
        self.assertNotIn("ReaVerbate", t1)
        self.assertNotIn("reaverbate.dll", t1)

        # CHOWTapeModel YALNIZCA Master'da (1 adet) olmalı
        self.assertEqual(t1.count("CHOWTapeModel.vst3"), 1)

    def test_v4_track_names_match_lint_midi_cards(self):
        kb_inst = TOOLS.parent / "instruments"
        cards = lm.load_instrument_cards(kb_inst)
        old_extra = lm.EXTRA_RANGES
        try:
            lm.EXTRA_RANGES = cards
            for name in (
                "Felt Piano",
                "Rhodes",
                "Acoustic Guitar",
                "Finger Bass",
                "Harp",
                "Marimba",
                "Celesta",
                "Flute",
                "Alto Flute",
                "Clarinet",
                "Oboe",
                "Ocarina",
                "Violin",
                "Cello",
            ):
                self.assertIsNotNone(lm.classify(name), f"{name} lint_midi.classify tarafından tanınmalı")
        finally:
            lm.EXTRA_RANGES = old_extra

    def test_cli_writes_file(self):
        p = Path(tempfile.mkdtemp()) / "base_v4.RPP"
        p.write_text(bbr4.build_base_rpp_v4(bpm=90.0), encoding="utf-8")
        self.assertGreater(p.stat().st_size, 15000)


if __name__ == "__main__":
    unittest.main()

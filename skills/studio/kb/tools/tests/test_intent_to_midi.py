"""intent_to_midi.py birim testleri: bayt-bayt determinizm, linter uyumu ve kural kancası."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
KB = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import intent_to_midi as itm  # noqa: E402
from midiio import read_midi  # noqa: E402


class IntentToMidiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.tpl = KB / "intents" / "_TEMPLATE.json"

    def test_byte_for_byte_determinism(self):
        m1 = self.tmp / "run1.mid"
        m2 = self.tmp / "run2.mid"
        itm.render_intent_to_midi(self.tpl, m1, allow_skeleton=True)
        itm.render_intent_to_midi(self.tpl, m2, allow_skeleton=True)
        self.assertEqual(m1.read_bytes(), m2.read_bytes(), "Aynı seed iki çalıştırmada bayt-bayt aynı MIDI üretmeli")

    def test_different_seed_changes_output(self):
        m1 = self.tmp / "s1.mid"
        m2 = self.tmp / "s2.mid"
        itm.render_intent_to_midi(self.tpl, m1, seed_override=1001, allow_skeleton=True)
        itm.render_intent_to_midi(self.tpl, m2, seed_override=2002, allow_skeleton=True)
        self.assertNotEqual(m1.read_bytes(), m2.read_bytes())

    def test_generated_midi_passes_linter(self):
        m = self.tmp / "tpl.mid"
        itm.render_intent_to_midi(self.tpl, m, allow_skeleton=True)
        mf = read_midi(m)
        self.assertGreater(len(mf.notes), 50)
        r = subprocess.run(
            [sys.executable, str(TOOLS / "lint_midi.py"), str(m), "--key", "C minor"],
            capture_output=True,
            text=True, encoding='utf-8',
        )
        self.assertEqual(r.returncode, 0, f"lint_midi hata verdi:\n{r.stdout}\n{r.stderr}")

    def test_rule_hook_registry(self):
        called = []

        def dummy_rule(score, params):
            called.append((params["kural"], len(score.tracks)))

        itm.register_rule(38, dummy_rule)
        try:
            m = self.tmp / "hook.mid"
            score = itm.render_intent_to_midi(self.tpl, m, allow_skeleton=True)
            self.assertIn(38, score.applied_rules)
            self.assertEqual(len(called), 1)
            self.assertEqual(called[0][0], 38)
        finally:
            itm._RULE_REGISTRY.pop(38, None)


if __name__ == "__main__":
    unittest.main()

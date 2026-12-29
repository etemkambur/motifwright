import json, subprocess, sys, tempfile, unittest, copy, shutil
from pathlib import Path
from unittest import mock

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import director  # noqa: E402
KB = TOOLS.parent
BASE = json.loads((KB / "intents" / "_TEMPLATE.json").read_text(encoding="utf-8"))


def run(d, *extra):
    p = Path(tempfile.mkdtemp()) / "i.json"
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    pr = subprocess.run([sys.executable, str(TOOLS / "director.py"), "validate", str(p), *extra],
                        capture_output=True, text=True, encoding='utf-8')
    return pr.returncode, pr.stdout


class DirectorTests(unittest.TestCase):
    def test_template_valid_with_skeleton(self):
        rc, out = run(BASE, "--allow-skeleton")
        self.assertEqual(rc, 0, out)

    def test_template_valid_without_skeleton_after_phase1(self):
        rc, out = run(BASE)
        self.assertEqual(rc, 0, out)

    def test_skeleton_card_blocked_by_default(self):
        # Fazlardan bağımsız izolasyon: gerçek bir 'iskelet' kartla engellemeyi doğrula
        tmp = Path(tempfile.mkdtemp())
        tmp_rules = tmp / "RULES"
        tmp_rules.mkdir()
        shutil.copy(KB / "RULES" / "conflicts.json", tmp_rules / "conflicts.json")
        for rid in (3, 7, 15, 20, 25, 38):
            st = "iskelet" if rid == 3 else "test_edildi"
            (tmp_rules / f"rule_{rid:02d}.yaml").write_text(f"id: {rid}\ndurum: {st}\n", encoding="utf-8")
        intent_p = tmp / "i.json"
        intent_p.write_text(json.dumps(BASE, ensure_ascii=False), encoding="utf-8")
        with mock.patch.object(director, "RULES_DIR", tmp_rules):
            rep_block = director.validate(intent_p, allow_skeleton=False)
            rep_allow = director.validate(intent_p, allow_skeleton=True)
        self.assertTrue(any("iskelet" in e for e in rep_block.e), rep_block.e)
        self.assertEqual(rep_allow.e, [])

    def test_hard_conflict_17_38(self):
        d = copy.deepcopy(BASE)
        d["kurallar"].append({"kural": 17, "rol": "ikincil", "bolumler": ["C"], "kapsam": "ikisi", "gerekce": "x"})
        rc, out = run(d, "--allow-skeleton")
        self.assertEqual(rc, 1)
        self.assertIn("HARD", out)

    def test_loop_unsafe_rule(self):
        d = copy.deepcopy(BASE)
        d["kurallar"].append({"kural": 22, "rol": "ikincil", "bolumler": ["D"], "kapsam": "ikisi", "gerekce": "x"})
        rc, out = run(d, "--allow-skeleton")
        self.assertEqual(rc, 1)
        self.assertIn("loop gövdesinde", out)

    def test_budget_14_15(self):
        d = copy.deepcopy(BASE)
        for n in (14, 14):
            d["kurallar"].append({"kural": n, "rol": "ikincil", "bolumler": ["C"], "kapsam": "ikisi", "gerekce": "x"})
        rc, out = run(d, "--allow-skeleton")
        self.assertEqual(rc, 1)
        self.assertIn("bütçe", out)

    def test_needs_unique_rule(self):
        d = copy.deepcopy(BASE)
        for k in d["kurallar"]:
            k.pop("parca_ozel", None)
        rc, out = run(d, "--allow-skeleton")
        self.assertEqual(rc, 1)

    def test_lab_required_rule_32(self):
        d = copy.deepcopy(BASE)
        d["kurallar"].append({"kural": 32, "rol": "ikincil", "bolumler": ["B"], "kapsam": "ikisi", "gerekce": "x"})
        rc, out = run(d, "--allow-skeleton")
        self.assertEqual(rc, 1)
        self.assertIn("lab", out)

    def test_k40_v2_allows_no_motif(self):
        d = copy.deepcopy(BASE)
        d["mod"] = "album"
        d["motifler"] = []
        d["kurallar"].append({"kural": "40-v2", "rol": "ikincil", "bolumler": ["D"], "kapsam": "lineer", "gerekce": "armonik/tini imzasi"})
        rc, out = run(d, "--allow-skeleton")
        self.assertEqual(rc, 0, out)

    def test_portfolio_flags_fm11_similar_form_ratios(self):
        tmp = Path(tempfile.mkdtemp())
        a = copy.deepcopy(BASE)
        b = copy.deepcopy(BASE)
        b["parca_id"] = "t02"
        b["global"]["tonalite"] = "D major"
        b["global"]["tempo_bpm"] = 70
        (tmp / "t01.json").write_text(json.dumps(a), encoding="utf-8")
        (tmp / "t02.json").write_text(json.dumps(b), encoding="utf-8")
        with mock.patch.object(director, "INTENTS_DIR", tmp):
            rep = director.portfolio()
        self.assertTrue(any("FM#11" in w for w in rep.w), rep.w)


if __name__ == "__main__":
    unittest.main()

"""Cozy Organic v4 Part 2 birim testleri: stil, motif, 12 brif portföyü ve 5 yükseltilmiş Python aracı."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import yaml
from scipy.io import wavfile

TOOLS = Path(__file__).resolve().parents[1]
KB = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import director  # noqa: E402
import humanize  # noqa: E402
import measure  # noqa: E402
import motif_ops  # noqa: E402
import similarity  # noqa: E402
from midiio import read_midi, write_midi  # noqa: E402

PPQ = 480
SR = 48000


def _write_wav(path: Path, x: np.ndarray) -> None:
    wavfile.write(str(path), SR, (np.clip(x, -1.0, 1.0) * 32767).astype(np.int16))


def _run_lint(path: Path, *extra: str) -> tuple[int, dict]:
    out = path.with_suffix(".json")
    p = subprocess.run(
        [sys.executable, str(TOOLS / "lint_midi.py"), str(path), "--json", str(out), *extra],
        capture_output=True,
        text=True, encoding='utf-8',
    )
    return p.returncode, json.loads(out.read_text(encoding="utf-8"))


class V4AssetsAndPortfolioTests(unittest.TestCase):
    def test_core_motif_valid_and_has_5_milestones(self):
        m = json.loads((KB / "motifs" / "core_lydian.json").read_text(encoding="utf-8"))
        self.assertEqual(motif_ops.validate_motif(m), [])
        self.assertEqual(len(m["ritim_iskeleti"]), 4)
        self.assertEqual(set(m["donum_noktasi_plani"].keys()), {"t01", "t04", "t08", "t10", "t12"})
        pitches = motif_ops.realize_pitches(m, start_pitch=63, key="Eb lydian")
        self.assertEqual(pitches, [63, 70, 69, 65])
        aug = motif_ops.augmentation(m, 2.0)
        self.assertEqual(aug["ritim_iskeleti"], [3.0, 2.0, 1.0, 4.0])

    def test_v4_style_yaml_loads_and_enforces_constraints(self):
        st = yaml.safe_load((KB / "styles" / "cozy_organic_v4.yaml").read_text(encoding="utf-8"))
        self.assertEqual(st["ad"], "cozy_organic_v4")
        self.assertEqual(st["tempo_bpm"]["min"], 56)
        self.assertEqual(st["tempo_bpm"]["max"], 112)
        self.assertEqual(st["olcu_tercihi"], ["4/4", "3/4", "6/8"])
        self.assertGreaterEqual(len(st["pad_ve_subbass_tekeli_yasagi"]["synth_pad_kapali_parcalar"]), 4)
        self.assertGreaterEqual(len(st["pad_ve_subbass_tekeli_yasagi"]["subbass_kapali_parcalar"]), 3)



class V4LintMidiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_lead_overuse_detected_and_breathing_passes(self):
        # 12 ölçü boyunca kesintisiz çalan Flute Melody (%100 aktif -> LEAD_OVERUSE)
        p_bad = self.tmp / "overuse.mid"
        notes_bad = [(i * PPQ, PPQ - 20, 64 + (i % 5), 68 + (i * 5) % 20) for i in range(48)]
        write_midi(p_bad, [{"name": "Flute Melody", "notes": notes_bad}], ppq=PPQ)
        _, rep_bad = _run_lint(p_bad, "--max-lead-activity", "0.65")
        self.assertIn("LEAD_OVERUSE", {i["code"] for i in rep_bad["items"]})

        # 12 ölçünün yarısında çalan Flute Melody + tüm sürede akor eşliği (%50 aktif -> temiz)
        p_ok = self.tmp / "breathe.mid"
        notes_mel = [(i * PPQ, PPQ - 40, 64 + (i % 5), 68 + (i * 5) % 20) for i in range(20)]
        notes_ch = [(b * 4 * PPQ, 4 * PPQ - 40, 48 + (b % 4) * 2, 60 + (b * 3) % 15) for b in range(12)]
        write_midi(p_ok, [{"name": "Flute Melody", "notes": notes_mel}, {"name": "Piano Chords", "notes": notes_ch}], ppq=PPQ)
        _, rep_ok = _run_lint(p_ok, "--max-lead-activity", "0.65")
        self.assertNotIn("LEAD_OVERUSE", {i["code"] for i in rep_ok["items"]})

    def test_repetitive_loop_flagged_over_16_bars(self):
        p = self.tmp / "loop18.mid"
        notes = []
        for b in range(20):
            base = b * 4 * PPQ
            for k, pt in enumerate((60, 64, 67, 71)):
                notes.append((base + k * PPQ, PPQ - 40, pt, 64 + (b + k) % 15))
        write_midi(p, [{"name": "Harp Chords", "notes": notes}], ppq=PPQ)
        _, rep = _run_lint(p, "--max-repeat-bars", "16")
        self.assertIn("REPETITIVE_LOOP", {i["code"] for i in rep["items"]})

    def test_melody_ceiling_flexible_79_vs_84(self):
        p = self.tmp / "c6.mid"
        write_midi(p, [{"name": "Flute Melody", "notes": [(0, PPQ, 84, 72)]}], ppq=PPQ)
        rc79, rep79 = _run_lint(p, "--melody-ceiling", "79")
        self.assertEqual(rc79, 1)
        self.assertIn("MELODY_CEILING", {i["code"] for i in rep79["items"]})
        rc84, rep84 = _run_lint(p, "--melody-ceiling", "84")
        self.assertEqual(rc84, 0, rep84)


class V4DirectorTests(unittest.TestCase):
    def _base_v4_intent(self) -> dict:
        d = copy.deepcopy(json.loads((KB / "intents" / "_TEMPLATE.json").read_text(encoding="utf-8")))
        d["stil"] = "cozy_organic_v4"
        d["mod"] = "album"
        d["global"]["olcu"] = "6/8"
        d["global"]["sure_sn"] = 210
        d["motifler"] = ["core_lydian"]
        d["golden_moment"] = {"bolum": "C", "aciklama": "Tekil altın an"}
        d["scene_map"] = [{"bolum": "A", "sahne": "Açılış", "muzikal_olay": "Gitar arpeji"}]
        d["soru_cevap_cifti"] = ["Flute", "Oboe"]
        d["breakdown"] = {"bolum": "D", "olculer": [40, 49]}
        d["kurallar"].append({"kural": "40-v3", "rol": "ikincil", "bolumler": ["D"], "kapsam": "lineer", "gerekce": "Çekirdek motif sentezi"})
        return d

    def test_v4_intent_validation_and_k40_v3(self):
        tmp = Path(tempfile.mkdtemp())
        d = self._base_v4_intent()
        p_ok = tmp / "ok_v4.json"
        p_ok.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        rep_ok = director.validate(p_ok)
        self.assertEqual(rep_ok.e, [], rep_ok.e)

        # Eksik golden_moment ve breakdown (sure >= 180) hata vermeli
        d_bad = copy.deepcopy(d)
        d_bad.pop("golden_moment")
        d_bad.pop("breakdown")
        p_bad = tmp / "bad_v4.json"
        p_bad.write_text(json.dumps(d_bad, ensure_ascii=False), encoding="utf-8")
        rep_bad = director.validate(p_bad)
        self.assertTrue(any("golden_moment" in e for e in rep_bad.e), rep_bad.e)
        self.assertTrue(any("breakdown" in e for e in rep_bad.e), rep_bad.e)

    def test_adjacent_portfolio_locks_fm16_fm18(self):
        tmp = Path(tempfile.mkdtemp())
        a = self._base_v4_intent()
        b = self._base_v4_intent()
        b["parca_id"] = "t02"
        b["global"]["tonalite"] = "D major"
        b["global"]["tempo_bpm"] = a["global"]["tempo_bpm"] + 4  # |ΔBPM| <= 6 + aynı ölçü 6/8!
        (tmp / "t01.json").write_text(json.dumps(a), encoding="utf-8")
        (tmp / "t02.json").write_text(json.dumps(b), encoding="utf-8")
        with mock.patch.object(director, "INTENTS_DIR", tmp):
            rep = director.portfolio(strict_adjacent=True)
        self.assertTrue(any("FM#16" in e and "açılış" in e for e in rep.e), rep.e)
        self.assertTrue(any("FM#16" in e and "Jaccard" in e for e in rep.e), rep.e)
        self.assertTrue(any("FM#18" in e for e in rep.e), rep.e)


class V4MeasureAndSimilarityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_v4_silence_threshold_allows_2s_breath_blocks_3_5s_dead_drop(self):
        # 1) 1.8 sn doğal sessizlik boşluğu -> v4_cozy_organic PASS!
        t = np.arange(SR * 14) / SR
        x_ok = np.zeros(len(t), dtype=np.float64)
        x_ok[(t >= 0.5) & (t < 6.0)] = 0.12 * np.sin(2 * np.pi * 330 * t[(t >= 0.5) & (t < 6.0)])
        x_ok[(t >= 7.8) & (t < 13.0)] = 0.12 * np.sin(2 * np.pi * 440 * t[(t >= 7.8) & (t < 13.0)])
        p_ok = self.tmp / "breath_ok.wav"
        _write_wav(p_ok, np.stack([x_ok, x_ok], 1))
        r_ok = measure.analyze(p_ok)
        self.assertEqual(r_ok["mid_track_silence_v4_count"], 0)
        v_ok = dict((m, st) for m, st, _ in measure.check_targets(r_ok, measure.DEFAULT_TARGETS, "v4_cozy_organic"))
        self.assertEqual(v_ok["mid_track_silence_count"], "PASS")
        # 16-bit taban gürültüsü yalancı alarmı kapalı (air_>10k <= 0.15%)
        self.assertEqual(v_ok["noise_floor_hf_flatness_gt8k"], "PASS")

        # 2) 3.6 sn tam ölü kopuş (< -68 dBFS) -> v4_cozy_organic FAIL!
        x_bad = np.zeros(len(t), dtype=np.float64)
        x_bad[(t >= 0.5) & (t < 4.5)] = 0.12 * np.sin(2 * np.pi * 330 * t[(t >= 0.5) & (t < 4.5)])
        x_bad[(t >= 8.2) & (t < 13.0)] = 0.12 * np.sin(2 * np.pi * 440 * t[(t >= 8.2) & (t < 13.0)])
        p_bad = self.tmp / "dead_drop.wav"
        _write_wav(p_bad, np.stack([x_bad, x_bad], 1))
        r_bad = measure.analyze(p_bad)
        self.assertGreaterEqual(r_bad["mid_track_silence_v4_count"], 1)
        v_bad = dict((m, st) for m, st, _ in measure.check_targets(r_bad, measure.DEFAULT_TARGETS, "v4_cozy_organic"))
        self.assertEqual(v_bad["mid_track_silence_count"], "FAIL")

    def test_pad_wall_detector(self):
        t = np.arange(SR * 10) / SR
        # %100 kesintisiz pad duvarı -> WARN
        wall = 0.1 * np.sin(2 * np.pi * 220 * t)
        p_wall = self.tmp / "pad_wall.wav"
        _write_wav(p_wall, np.stack([wall, wall], 1))
        mw = measure.pad_wall_metrics(p_wall)
        self.assertTrue(mw["pad_wall_warn"])
        self.assertGreater(mw["pad_active_ratio"], 0.85)

        # %50 nefes alan pad -> temiz
        half = np.where(t < 5.0, wall, 0.0)
        p_ok = self.tmp / "pad_ok.wav"
        _write_wav(p_ok, np.stack([half, half], 1))
        mo = measure.pad_wall_metrics(p_ok)
        self.assertFalse(mo["pad_wall_warn"])

    def test_similarity_reports_palette_and_tempo_meter(self):
        a = {
            "tempo_bpm": 72, "olcu": "4/4", "tonalite": {"tonic": "C", "mode": "major"},
            "ortalama_chroma": [1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1],
            "bant_yuzde": {"sub": 5, "low": 20, "lowmid": 30, "mid": 30, "high": 12, "air": 3},
            "akor_dongusu_ilk16": ["C", "F", "G"],
            "aktif_enstrumanlar": ["Mikor_Piano_Felt", "VPO3 cello", "SSO Concert Harp"],
        }
        b = copy.deepcopy(a)
        b["tempo_bpm"] = 76
        b["aktif_enstrumanlar"] = ["Mikor_Piano_Felt", "VPO3 cello", "VPO3 flute"]
        c = similarity.compare(a, b)
        self.assertAlmostEqual(c["palet_jaccard"], 0.5, places=2)
        self.assertTrue(c["tempo_olcu_yakin"])


class V4HumanizePhysicsTests(unittest.TestCase):
    def test_v4_lab_tables_and_family_physics(self):
        tmp = Path(tempfile.mkdtemp())
        src = tmp / "v4_phys.mid"
        out = tmp / "v4_phys_h.mid"

        # 1) Woodwind: 6 ölçü boyunca kesintisiz 1/4 notalar (nefes boşluğu eklendiğini doğrula)
        ww_notes = [(1920 + i * PPQ, PPQ - 10, 67 + (i % 4), 76) for i in range(24)]
        # 2) Classical Guitar: 7 eşzamanlı nota (maks 6'ya indirgenmeli + 18-35 ms strum)
        gt_notes = [(1920, PPQ * 2, pt, 74) for pt in (40, 47, 52, 56, 59, 64, 68)]
        # 3) Ukulele: 5 eşzamanlı nota (maks 4'e indirgenmeli)
        uk_notes = [(1920, PPQ * 2, pt, 72) for pt in (60, 64, 67, 72, 76)]
        # 4) 2nd Violin: v4 lab ~210 ms atak telafisi + CC1 yay hareketi
        vn2_notes = [(1920 + i * 960, 900, 69 + (i % 3), 74) for i in range(8)]
        # 5) Mikor Felt Piano: v4 lab ~20 ms atak telafisi + CC11 ifade
        mk_notes = [(1920 + i * 480, 440, 60 + (i % 5), 72) for i in range(8)]

        write_midi(
            src,
            [
                {"name": "Alto Flute", "channel": 0, "notes": ww_notes},
                {"name": "Classical Guitar", "channel": 1, "notes": gt_notes},
                {"name": "Ukulele", "channel": 2, "notes": uk_notes},
                {"name": "2nd Violin", "channel": 3, "notes": vn2_notes},
                {"name": "Mikor Felt Piano", "channel": 4, "notes": mk_notes},
            ],
            ppq=PPQ,
            tempo_bpm=80.0,
            time_sig=(4, 4),
        )
        rep = humanize.humanize_file(src, out, seed=42)
        mf = read_midi(out)

        # v4 lab onset comp & CC yönlendirmesi
        self.assertGreaterEqual(rep["tracks"]["2nd Violin"]["attack_comp_ms"], 200.0)
        self.assertEqual(rep["tracks"]["2nd Violin"]["preferred_cc"], 1)
        self.assertGreaterEqual(rep["tracks"]["Alto Flute"]["attack_comp_ms"], 75.0)
        self.assertEqual(rep["tracks"]["Mikor Felt Piano"]["preferred_cc"], 11)

        # Gitar maks 6 ses + 18-35 ms strum yayılımı
        gt_idx = mf.track_names.index("Classical Guitar")
        gt_out = sorted((n for n in mf.notes if n.track == gt_idx), key=lambda n: n.start)
        self.assertEqual(len(gt_out), 6)
        strum_ms = mf.ticks_to_ms(gt_out[-1].start - gt_out[0].start, gt_out[0].start)
        self.assertGreaterEqual(strum_ms, 15.0)
        self.assertLessEqual(strum_ms, 45.0)

        # Ukulele maks 4 ses
        uk_idx = mf.track_names.index("Ukulele")
        uk_out = [n for n in mf.notes if n.track == uk_idx]
        self.assertEqual(len(uk_out), 4)

        # Woodwind nefes boşluğu (>= 220 ms en az bir boşluk oluşmuş olmalı)
        ww_idx = mf.track_names.index("Alto Flute")
        ww_out = sorted((n for n in mf.notes if n.track == ww_idx), key=lambda n: n.start)
        gaps_ms = [mf.ticks_to_ms(ww_out[i + 1].start - ww_out[i].end, ww_out[i].start) for i in range(len(ww_out) - 1)]
        self.assertTrue(any(g >= 220.0 for g in gaps_ms), f"Woodwind nefes boşluğu yok: max={max(gaps_ms):.1f} ms")

        # Mikor Felt Piano CC11 üretmiş olmalı (CC1 değil)
        mk_idx = mf.track_names.index("Mikor Felt Piano")
        mk_ccs = {cc for (ti, _t, _ch, cc, _v) in mf.cc_events if ti == mk_idx}
        self.assertIn(11, mk_ccs)
        self.assertNotIn(1, mk_ccs)


if __name__ == "__main__":
    unittest.main()

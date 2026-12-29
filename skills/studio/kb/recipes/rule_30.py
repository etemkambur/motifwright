#!/usr/bin/env python3
"""Kural 30 Reçetesi (Faz 3.3): Unquantized 'Sarhoş' Mikro-Zamanlama (15-35 ms laid-back / drag).

Zorunlu sıra (RULES/CONFLICTS.md #1):
  1. ÖNCE örnek bankası atak telafisi (lab/velocity_table.json: VPO3 1. Keman sustain = -130 ms)
  2. SONRA melodiye +22 ms laid-back + Gaussian motor gürültüsü + 1/f sürüklenme
  3. Bas izi kilitli (laid-back = 0 ms, sadece ±2 ms motor titreşimi)

Kullanım:
  python recipes/rule_30.py --seed 1
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB = HERE.parent
OUT_DIR = HERE / "out"
sys.path.insert(0, str(KB / "tools"))

import humanize  # noqa: E402
from midiio import write_midi  # noqa: E402

PPQ = 480


def build_raw_midi(path: Path) -> None:
    """1 ölçülük hazırlık (pre-roll, tick 1920+) ile C minör 8 ölçülük ham (tam grid) MIDI üretir."""
    pre = PPQ * 4  # 1 ölçü pre-roll (negatif atak telafisinin tick 0'da kırpılmaması için)
    mel_pitches = [60, 62, 63, 67, 65, 63, 62, 60, 63, 65, 67, 70, 68, 67, 65, 63]
    mel_notes = []
    for bar in range(8):
        t0 = pre + bar * PPQ * 4
        for step in range(4):
            p = mel_pitches[(bar * 2 + step) % len(mel_pitches)]
            vel = 84 if step == 0 else (76 if step == 2 else 68)
            mel_notes.append((t0 + step * PPQ, int(PPQ * 0.85), p, vel))

    bas_roots = [36, 36, 44, 44, 41, 41, 43, 36]
    bas_notes = []
    for bar, r in enumerate(bas_roots):
        t0 = pre + bar * PPQ * 4
        for beat in (0, 2):
            bas_notes.append((t0 + beat * PPQ, int(PPQ * 1.85), r, 86 if beat == 0 else 78))

    str_pitches = [67, 67, 68, 68, 65, 65, 67, 67]
    str_notes = [(pre + bar * PPQ * 4, int(PPQ * 3.85), p, 74) for bar, p in enumerate(str_pitches)]

    write_midi(
        path,
        [
            {"name": "Piano", "channel": 0, "notes": mel_notes},
            {"name": "Sub Bass", "channel": 1, "notes": bas_notes},
            {"name": "1st Violin", "channel": 2, "notes": str_notes},
        ],
        ppq=PPQ,
        tempo_bpm=88.0,
        time_sig=(4, 4),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--laid-back-ms", type=float, default=22.0)
    ap.add_argument("--sigma-ms", type=float, default=6.5)
    a = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw_mid = OUT_DIR / f"rule_30_seed{a.seed}_raw.mid"
    hum_mid = OUT_DIR / f"rule_30_seed{a.seed}.mid"
    build_raw_midi(raw_mid)

    rep = humanize.humanize_file(
        raw_mid,
        hum_mid,
        seed=a.seed,
        laid_back_ms=a.laid_back_ms,
        sigma_ms=a.sigma_ms,
        drift_ms=3.0,
        apply_attack_comp=True,
        loop_safe=False,
        cc_breath=True,
    )

    # Lint (--stage humanized) + midi_view
    lint_r = subprocess.run(
        [sys.executable, str(KB / "tools" / "lint_midi.py"), str(hum_mid), "--key", "C minor", "--stage", "humanized"],
        capture_output=True, text=True,
    )
    mv_path = OUT_DIR / f"rule_30_seed{a.seed}_midi_view.txt"
    subprocess.run(
        [sys.executable, str(KB / "tools" / "midi_view.py"), str(hum_mid), "--out", str(mv_path)],
        capture_output=True, text=True,
    )

    p_info = rep["tracks"]["Piano"]
    b_info = rep["tracks"]["Sub Bass"]
    v_info = rep["tracks"]["1st Violin"]
    ok_lb = 15.0 <= p_info["laid_back_mean_ms"] <= 35.0 and p_info["laid_back_sigma_ms"] > 0.0
    ok_lock = abs(b_info["laid_back_mean_ms"]) <= 4.0
    ok_order = v_info["attack_comp_ms"] >= 120.0 and v_info["total_shift_mean_ms"] < -80.0
    ok_lint = lint_r.returncode == 0 and "TOO_QUANTIZED" not in lint_r.stdout and "FLAT_VELOCITY" not in lint_r.stdout
    passed = bool(ok_lb and ok_lock and ok_order and ok_lint)

    out_rep = {
        "rule": 30, "seed": a.seed, "raw_midi": str(raw_mid), "humanized_midi": str(hum_mid),
        "humanize_report": rep, "lint_rc": lint_r.returncode,
        "checks": {"laid_back_in_15_35_and_sigma_pos": ok_lb, "bass_locked": ok_lock, "attack_comp_first": ok_order, "lint_humanized_ok": ok_lint},
        "pass": passed, "reliability": "ölçüldü",
    }
    (OUT_DIR / f"rule_30_seed{a.seed}_report.json").write_text(json.dumps(out_rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Kural 30 (seed={a.seed}) Piano lb={p_info['laid_back_mean_ms']:+.2f}±{p_info['laid_back_sigma_ms']:.2f}ms | "
        f"Bass lock={b_info['laid_back_mean_ms']:+.2f}ms | Violin comp=-{v_info['attack_comp_ms']:.0f}ms "
        f"net={v_info['total_shift_mean_ms']:+.1f}ms | {'PASS' if passed else 'FAIL'}"
    )
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

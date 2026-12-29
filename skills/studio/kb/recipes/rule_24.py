#!/usr/bin/env python3
"""Kural 24 — Kromatik Medyant Geçişleri (Cm -> Abm -> Ebm gibi ±3/±4 yarım ses kök kaymaları).
Parametreler: kok_hareketi=±3/±4 y.s. (teorik), art_arda<=2 (teorik/sezgisel), ortak ses köprüsü.
Kabul testi: Tonalite önce kurulur (Cm-Fm-Cm), ardından art arda en fazla 2 kromatik medyant
(Cm -> Abm [-4 y.s., ortak ses Eb] -> Ebm [-5/veya Cm->Em +4 y.s.]); ortak ses voice-leading.
Kullanım: python recipes/rule_24.py --seed 1
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import random
import sys
from pathlib import Path

KB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KB / "tools"))
from midiio import write_midi  # noqa: E402

PPQ = 480


def build_rule_24(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # 1-2: Cm tonik kurulumu, 3: Fm (diyatonik hazırlık), 4: Cm (tonik teyit)
    # 5: Abm (Cm -> Abm: -4 y.s. kromatik medyant, ortak ses Eb=63 sabit, C->B(Cb), G->Ab!)
    # 6: Em  (Abm -> Em: -4 y.s. 2. kromatik medyant, ortak ses B=71/59 sabit, Ab->G, Eb->E!)
    # 7: G   (dominant köprü, ortak ses B sabit) -> 8: Cm (eve dönüş)
    prog = [
        ("Cm",  0,  36, [60, 63, 67], [72, 75, 74, 72]),
        ("Cm",  0,  36, [60, 63, 67], [79, 75, 72]),
        ("Fm",  5,  41, [60, 65, 68], [77, 75, 72]),
        ("Cm",  0,  36, [60, 63, 67], [75, 74, 72]),
        ("Abm", 8,  44, [59, 63, 68], [75, 76, 75, 71]),  # kromatik medyant #1 (-4 y.s., ortak Eb)
        ("Em",  4,  40, [59, 64, 67], [71, 76, 74, 71]),  # kromatik medyant #2 (-4 y.s., ortak B)
        ("G",   7,  43, [59, 62, 67], [71, 74, 71, 67]),  # dominant dönüş (eğik ortak B -> paralel 5'li yok)
        ("Cm",  0,  36, [60, 63, 67], [72, 75, 72]),      # tonik kapanış
    ]

    chd_notes, bas_notes, mel_notes = [], [], []
    for bi, (sym, _rpc, bp, voicing, mline) in enumerate(prog):
        t0 = bi * bar
        is_cm = bi in (4, 5)
        b_vel = (84 if is_cm else 72) + rng.randint(-3, 3)
        bas_notes.append((t0, int(bar * 0.95), bp, b_vel))
        for vi, p in enumerate(voicing):
            chd_notes.append((t0, int(bar * 0.92), p, (76 if is_cm else 64) + vi * 2 + rng.randint(-3, 3)))
        step = bar // len(mline)
        for mi, mp in enumerate(mline):
            v = max(45, min(115, (88 if is_cm else 78) + (5 if mi == 0 else -4) + rng.randint(-4, 4)))
            mel_notes.append((t0 + mi * step, int(step * 0.86), mp, v))

    # Kromatik medyant geçişlerini doğrula (ölçü 4->5: 0->8 = -4 y.s., ölçü 5->6: 8->4 = -4 y.s.)
    cm_moves = []
    for idx in (4, 5):
        r_prev = prog[idx - 1][1]
        r_now = prog[idx][1]
        diff = (r_now - r_prev) % 12
        signed = diff - 12 if diff > 6 else diff
        common = set(p % 12 for p in prog[idx - 1][3]) & set(p % 12 for p in prog[idx][3])
        cm_moves.append({"from": prog[idx - 1][0], "to": prog[idx][0], "root_delta_st": signed, "common_tone_count": len(common)})

    tracks = [
        {"name": "Violin", "channel": 0, "notes": mel_notes, "cc": [(0, 1, 74), (4 * bar, 1, 108), (7 * bar, 1, 72)]},
        {"name": "Piano", "channel": 1, "notes": chd_notes, "cc": []},
        {"name": "Sub Bass", "channel": 2, "notes": bas_notes, "cc": []},
    ]
    all_third = all(abs(m["root_delta_st"]) in (3, 4) for m in cm_moves)
    has_ct = all(m["common_tone_count"] >= 1 for m in cm_moves)
    metrics = {
        "rule": 24,
        "seed": seed,
        "chromatic_mediant_moves": cm_moves,
        "consecutive_count": len(cm_moves),
        "intentional_chromaticism": True,
        "pass": all_third and has_ct and len(cm_moves) <= 2,
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_24_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_24(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=84.0)
    print(f"Kural 24 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

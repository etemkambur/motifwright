#!/usr/bin/env python3
"""Kural 28 — Ters Yönlü Melodik Hareket (Contrary Motion: melodi yükselirken bas iner).
Parametreler: yon_zitligi >= %60 (ölçüldü), uygulama=melodi <-> bas dış sesler.
Kabul testi: Eşzamanlı melodi ve bas hareketlerinin >= %60'ı zıt yönlü (dm * db < 0);
lint_midi 0 hata ve 0 paralel beşli uyarısı.
Kullanım: python recipes/rule_28.py --seed 1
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


def build_rule_28(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    # 8 yarım-ölçülük (2 vuruşluk) armonik hareket çifti: C minor içinde dış sesler ters yönde açılıp kapanır
    # (melody_pitch, bass_pitch) — her adımda melodi ↑ iken bas ↓ (ve tersi), paralel 5'li/oktav yok!
    pairs = [
        (67, 48),  # G4 / C3 (Cm)
        (68, 46),  # Ab4 (+1) / Bb2 (-2)  -> TERS (Fm7/Bb -> Eb/Bb)
        (72, 44),  # C5 (+4)  / Ab2 (-2)  -> TERS (Abmaj7)
        (74, 43),  # D5 (+2)  / G2  (-1)  -> TERS (G)
        (75, 41),  # Eb5 (+1) / F2  (-2)  -> TERS (Fm7)
        (74, 43),  # D5 (-1)  / G2  (+2)  -> TERS (G)
        (72, 44),  # C5 (-2)  / Ab2 (+1)  -> TERS (Ab)
        (71, 46),  # B4 (-1)  / Bb2 (+2)  -> TERS (geçiş) -> düzeltelim: diyatonik G2->C3
    ]
    # Son iki adımı C minor diyatonik kadansa oturt:
    pairs = [
        (67, 48),  # G4 / C3 (Cm)
        (68, 46),  # Ab4 (+1) / Bb2 (-2)  TERS (Bb7sus)
        (72, 44),  # C5 (+4)  / Ab2 (-2)  TERS (Ab)
        (74, 43),  # D5 (+2)  / G2  (-1)  TERS (G)
        (75, 39),  # Eb5 (+1) / Eb2 (-4)  TERS (Eb — oktav ters yönle yaklaşır: legal!)
        (74, 41),  # D5 (-1)  / F2  (+2)  TERS (Dm7b5/F)
        (71, 43),  # B4 (-3)  / G2  (+2)  TERS (G)
        (72, 36),  # C5 (+1)  / C2  (-7)  TERS (Cm tam kadans — ters yönlü oktav!)
    ]

    step = 2 * PPQ  # 2 vuruş = yarım ölçü (toplam 4 ölçü)
    mel_notes, bas_notes = [], []
    for i, (mp, bp) in enumerate(pairs):
        t0 = i * step
        mv = max(55, min(115, 84 + (6 if i in (0, 4, 7) else -3) + rng.randint(-4, 4)))
        bv = max(55, min(115, 80 + (5 if i in (0, 4, 7) else -3) + rng.randint(-4, 4)))
        mel_notes.append((t0, int(step * 0.90), mp, mv))
        bas_notes.append((t0, int(step * 0.92), bp, bv))

    # Yön zıtlığı ölçümü
    contrary = 0
    moving = 0
    for (m0, b0), (m1, b1) in zip(pairs, pairs[1:]):
        dm, db = m1 - m0, b1 - b0
        if dm != 0 and db != 0:
            moving += 1
            if dm * db < 0:
                contrary += 1
    ratio = contrary / max(moving, 1)

    tracks = [
        {"name": "Violin", "channel": 0, "notes": mel_notes, "cc": [(0, 1, 76), (4 * step, 1, 108), (7 * step, 1, 80)]},
        {"name": "Sub Bass", "channel": 1, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 28,
        "seed": seed,
        "moving_steps": moving,
        "contrary_steps": contrary,
        "contrary_ratio": round(ratio, 4),
        "pass": ratio >= 0.60,
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_28_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_28(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=86.0)
    print(f"Kural 28 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

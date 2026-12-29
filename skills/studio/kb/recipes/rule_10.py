#!/usr/bin/env python3
"""Kural 10 — Oktav ve Tessitura Kaydırma (Aynı motifi ±1 oktav kaydırarak enerji değiştirme).
Parametreler: kaydirma=±12 y.s. (teorik), motif_birebir=pitch-class %100 korunur (ölçüldü).
Kabul testi: Pitch-class dizisi birebir aynı, oktav farklı; lint_midi RANGE hatası = 0.
Kullanım: python recipes/rule_10.py --seed 1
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
from lint_midi import classify  # noqa: E402
from midiio import write_midi  # noqa: E402
import motif_ops as mo  # noqa: E402

PPQ = 480


def build_rule_10(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    motif = json.loads((KB / "motifs" / "m01_arch_minor.json").read_text(encoding="utf-8"))
    # Bölüm A (ölçü 1-4): orta-koyu kayıt (C4=60); Bölüm B (ölçü 5-8): +1 oktav yukarı (C5=72)
    base_pitches = mo.realize_pitches(motif, start_pitch=60, key="C minor")
    shift_oct = 12
    high_pitches = [p + shift_oct for p in base_pitches]
    # Aralık kontrolü (Flüt/Keman/Piyano için güvenli aralık)
    cls = classify("Violin")
    lo, hi = (cls[1], cls[2]) if cls else (55, 103)
    assert all(lo <= p <= hi for p in base_pitches + high_pitches), "Enstrüman aralığı aşıldı"

    mel_notes = []
    bas_notes = []
    chd_notes = []
    bar_ticks = 4 * PPQ
    rhythms = motif["ritim_iskeleti"]

    # 8 ölçü: 1-4 orta kayıt (vel ~68), 5-8 +1 oktav parlak kayıt (vel ~94) + oktav katlama
    chord_roots = [(36, [60, 63, 67]), (44, [60, 63, 68]), (41, [60, 65, 68]), (43, [59, 62, 67])]
    for bar in range(8):
        t0 = bar * bar_ticks
        is_high = bar >= 4
        pseq = high_pitches if is_high else base_pitches
        vel_base = 94 if is_high else 66
        # Her 2 ölçüde 1 cümle (nefes boşluğu) veya B'de her ölçüde yoğunlaşan enerji
        play_mel = (bar % 2 == 0) or is_high
        if play_mel:
            cur = t0
            for i, (p, beats) in enumerate(zip(pseq, rhythms)):
                dur = int(round(beats * PPQ))
                v = max(30, min(122, vel_base + (6 if i == 0 else (-4 if i == len(pseq) - 1 else 0)) + rng.randint(-3, 3)))
                mel_notes.append((cur, int(dur * 0.88), p, v))
                cur += dur
        root_b, triad = chord_roots[bar % 4]
        bas_notes.append((t0, int(bar_ticks * 0.94), root_b, 64 + (16 if is_high else 0) + rng.randint(-3, 3)))
        for vi, cp in enumerate(triad):
            chd_notes.append((t0, int(bar_ticks * 0.90), cp, 52 + (14 if is_high else 0) + vi + rng.randint(-3, 3)))

    tracks = [
        {"name": "Violin", "channel": 0, "notes": mel_notes, "cc": [(0, 1, 64), (4 * bar_ticks, 1, 108)]},
        {"name": "Piano", "channel": 1, "notes": chd_notes, "cc": []},
        {"name": "Sub Bass", "channel": 2, "notes": bas_notes, "cc": []},
    ]
    pc_a = [p % 12 for p in base_pitches]
    pc_b = [p % 12 for p in high_pitches]
    metrics = {
        "rule": 10,
        "seed": seed,
        "section_a_pitches": base_pitches,
        "section_b_pitches": high_pitches,
        "pitch_class_identical": pc_a == pc_b,
        "octave_shift_semitones": high_pitches[0] - base_pitches[0],
        "pass": (pc_a == pc_b) and (high_pitches[0] - base_pitches[0] == 12),
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", help="Çıktı MIDI yolu")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_10_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_10(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=92.0)
    print(f"Kural 10 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

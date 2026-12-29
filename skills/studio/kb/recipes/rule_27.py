#!/usr/bin/env python3
"""Kural 27 — Kanonik Gecikmeli Takip (Stretto Entry — 1 ölçü geriden giren ikinci ses).
Parametreler: gecikme=1 ölçü (1920 tick, ölçüldü), aralik_profili=birebir (-12 y.s. alt oktav kopyası).
Kabul testi: İkinci ses (Clarinet, comes) = birinci sesin (Flute, dux) tam 1 ölçü gecikmeli birebir
aralık kopyası; lint_midi 0 hata ve 0 paralel beşli uyarısı.
Kullanım: python recipes/rule_27.py --seed 1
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


def build_rule_27(seed: int = 1, delay_bars: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    delay_ticks = delay_bars * bar
    # Kanona uygun tasarlanmış 4 ölçülük dux (Flute, C5-A♭5) — C minor pedal/konsonans uyumlu,
    # 1 ölçü gecikmeli alt oktav comes (Clarinet, C4-A♭4) ile paralel 5'li/oktav üretmez!
    dux_spec = [
        # Ölçü 1 (C minor eksen — C5, Eb5, G5, F5)
        (0.0, 1.0, 72), (1.0, 1.0, 75), (2.0, 1.0, 79), (3.0, 1.0, 77),
        # Ölçü 2 (comes altta 60, 63, 67, 65 iken: aralıklar 15(m3), 14(M2/9), 5(P4), 9(M6) — paralel 5'li yok!)
        (4.0, 1.0, 75), (5.0, 0.5, 77), (5.5, 0.5, 75), (6.0, 1.0, 72), (7.0, 1.0, 74),
        # Ölçü 3 (comes altta 63, 65, 60, 62 iken: aralıklar 12(P8 ters), 15(m3), 19(P5 eğik), 13(m2/9))
        (8.0, 1.0, 75), (9.0, 1.0, 80), (10.0, 1.0, 79), (11.0, 1.0, 75),
        # Ölçü 4 (comes altta 63, 68, 67, 63 iken: aralıklar 16(M3), 9(M6), 5(P4), 9(M6))
        (12.0, 1.0, 79), (13.0, 1.0, 77), (14.0, 2.0, 72),
    ]
    dux_notes = []
    comes_notes = []
    for i, (sb, db, p) in enumerate(dux_spec):
        st = int(round(sb * PPQ))
        dt = int(round(db * PPQ * 0.88))
        v1 = max(55, min(115, 88 + (6 if sb % 4 == 0 else -4) + rng.randint(-3, 3)))
        v2 = max(50, min(108, 78 + (6 if sb % 4 == 0 else -4) + rng.randint(-3, 3)))
        dux_notes.append((st, dt, p, v1))
        # Comes: tam delay_ticks gecikmeli ve -12 yarım ses (1 oktav aşağı — farklı register & tını)
        comes_notes.append((st + delay_ticks, dt, p - 12, v2))

    # Dux 5. ölçüde sakin kapanış notasıyla comes'i tamamlar
    dux_notes.append((4 * bar, int(bar * 0.90), 72, 70))

    dux_iv = [b[2] - a[2] for a, b in zip(dux_notes[: len(dux_spec)], dux_notes[1 : len(dux_spec)])]
    comes_iv = [b[2] - a[2] for a, b in zip(comes_notes, comes_notes[1:])]
    delay_match = all(c[0] - d[0] == delay_ticks for d, c in zip(dux_notes[: len(comes_notes)], comes_notes))

    tracks = [
        {"name": "Flute", "channel": 0, "notes": dux_notes, "cc": [(0, 1, 88), (2 * bar, 1, 102)]},
        {"name": "Clarinet", "channel": 1, "notes": comes_notes, "cc": [(delay_ticks, 1, 82), (3 * bar, 1, 96)]},
    ]
    metrics = {
        "rule": 27,
        "seed": seed,
        "delay_bars": delay_bars,
        "delay_ticks": delay_ticks,
        "transposition_st": -12,
        "interval_profile_identical": dux_iv == comes_iv,
        "delay_exact": delay_match,
        "pass": (dux_iv == comes_iv) and delay_match,
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--delay-bars", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_27_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_27(seed=a.seed, delay_bars=a.delay_bars)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=92.0)
    print(f"Kural 27 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

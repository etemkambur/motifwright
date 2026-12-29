#!/usr/bin/env python3
"""Kural 1 — Hipnotik Ostinato + Beklenmedik Zaman Takılması (Stutter / Loop-Glitch).
Parametreler: ostinato_uzunlugu=1 ölçü (teorik), takilma=1/16 nota (ölçüldü), siklik=16 ölçüde 1 (<= toplam/8).
Kabul testi: İlk 8 ölçü tam oturmuş ostinato; 12. ölçüde tek 1/16 takılma; takılma dışı ölçülerde
nota kümesi >= %90 özdeş; takılma sayısı <= toplam_ölçü / 8.
Kullanım: python recipes/rule_01.py --seed 1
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


def build_rule_01(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # 1 ölçülük hipnotik 3+3+2 marimba/piyano ostinato hücresi (C minor: C4-G4-Eb4-G4-C4-G4-F4-G4)
    cell = [
        (0.0, 0.45, 60), (0.5, 0.45, 67), (1.0, 0.45, 63), (1.5, 0.45, 67),
        (2.0, 0.45, 60), (2.5, 0.45, 67), (3.0, 0.45, 65), (3.5, 0.45, 67),
    ]
    total_bars = 16
    stutter_bars = {11}  # 12. ölçü (0-indexed 11: ilk 8 ölçü oturmuş, loop dikişi 15 değil!)
    ost_notes = []
    bas_notes = []
    bass_cycle = [36, 36, 44, 41]  # Cm - Cm - Ab - Fm (4 ölçülük yavaş taban)

    bar_pitch_sets = []
    for b in range(total_bars):
        t0 = b * bar
        bp = bass_cycle[(b // 2) % len(bass_cycle)]
        bas_notes.append((t0, int(bar * 0.94), bp, 76 + (5 if b % 4 == 0 else -3) + rng.randint(-3, 3)))
        b_pitches = []
        if b in stutter_bars:
            # Beklenmedik 1/16 takılma: 3. vuruşta (2.0..2.75) 60->67->60 hızlı stutter + kısa kesinti
            stutter_cell = [
                (0.0, 0.45, 60), (0.5, 0.45, 67), (1.0, 0.45, 63), (1.5, 0.45, 67),
                (2.0, 0.22, 60), (2.25, 0.22, 60), (2.5, 0.22, 60), (2.75, 0.20, 67),
                # 3.0-3.5 kısa nefes boşluğu (glitch duraksaması), 3.5 dönüş
                (3.5, 0.45, 67),
            ]
            for i, (sb, db, p) in enumerate(stutter_cell):
                v = max(48, min(118, (96 if 2.0 <= sb < 3.0 else 80) + rng.randint(-4, 4)))
                ost_notes.append((t0 + int(round(sb * PPQ)), int(round(db * PPQ)), p, v))
                b_pitches.append(p)
        else:
            for i, (sb, db, p) in enumerate(cell):
                accent = 8 if i in (0, 3, 6) else -4  # 3+3+2 hafif vurgu
                v = max(45, min(110, 78 + accent + rng.randint(-4, 4)))
                ost_notes.append((t0 + int(round(sb * PPQ)), int(round(db * PPQ)), p, v))
                b_pitches.append(p)
        bar_pitch_sets.append(b_pitches)

    ref_seq = bar_pitch_sets[0]
    non_stutter = [bar_pitch_sets[b] for b in range(total_bars) if b not in stutter_bars]
    same_ratio = sum(1 for seq in non_stutter if seq == ref_seq) / max(len(non_stutter), 1)
    max_allowed_stutters = total_bars // 8

    tracks = [
        {"name": "Marimba", "channel": 0, "notes": ost_notes, "cc": []},
        {"name": "Sub Bass", "channel": 1, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 1,
        "seed": seed,
        "total_bars": total_bars,
        "stutter_bars_1based": [b + 1 for b in sorted(stutter_bars)],
        "stutter_count": len(stutter_bars),
        "max_allowed_stutters": max_allowed_stutters,
        "non_stutter_identity_ratio": round(same_ratio, 4),
        "first_stutter_after_bar_8": min(stutter_bars) >= 8,
        "pass": (same_ratio >= 0.90) and (len(stutter_bars) <= max_allowed_stutters) and (min(stutter_bars) >= 8),
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_01_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_01(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=108.0)
    print(f"Kural 1 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

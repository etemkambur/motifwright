#!/usr/bin/env python3
"""Kural 16 — Polifonik Kontra-Melodi (Ana melodinin boşluklarını ören ikinci bağımsız melodi).
Parametreler: bosluk_dolumu >= %70 (ölçüldü), ritim_bagimsizligi <= %25 aynı onset (ölçüldü).
Kabul testi: Kontra-melodi onset'lerinin >= %70'i ana melodi boşluk/uzun nota gövdesinde;
lint_midi paralel beşli/oktav uyarısı = 0.
Kullanım: python recipes/rule_16.py --seed 1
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


def build_rule_16(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # Ana melodi (Flüt, C5-A5): vuruş 1-2'de aktif, vuruş 3-4'te nefes boşluğu (veya uzun nota)
    main_spec = [
        # (start_beat, dur_beat, pitch) — her ölçüde belirgin nefes boşlukları
        (0.0, 0.85, 72), (1.0, 0.45, 74), (1.5, 0.45, 75), (2.0, 0.45, 79),  # ölçü 1: 2.5-4.0 boş
        (4.0, 0.85, 80), (5.0, 0.45, 79), (5.5, 0.45, 75),                   # ölçü 2: 6.0-8.0 boş
        (8.0, 0.85, 77), (9.0, 0.45, 75), (9.5, 0.45, 74), (10.0, 0.45, 72), # ölçü 3: 10.5-12.0 boş
        (12.0, 0.85, 74), (13.0, 0.45, 71), (13.5, 0.85, 72),                # ölçü 4: 14.5-16.0 boş
    ]
    # Kontra-melodi (Klarnet, A#3-F4 — farklı tını + alt kayıt, ses kesişimi yok, ters yönlü hareket)
    # Onset'ler neredeyse tamamen ana melodinin sessiz boşluklarına oturur (>= %85 boşlukta, %0 çakışma)
    counter_spec = [
        (2.5, 0.45, 63), (3.0, 0.45, 62), (3.5, 0.45, 60),                   # ölçü 1 boşluğu (inen)
        (6.0, 0.45, 58), (6.5, 0.45, 60), (7.0, 0.45, 62), (7.5, 0.45, 63),  # ölçü 2 boşluğu (çıkan)
        (10.5, 0.45, 65), (11.0, 0.45, 63), (11.5, 0.45, 62),                # ölçü 3 boşluğu (inen)
        (14.5, 0.45, 60), (15.0, 0.45, 59), (15.5, 0.45, 60),                # ölçü 4 boşluğu
    ]

    main_notes = []
    for sb, db, p in main_spec:
        v = max(45, min(115, 86 + (6 if sb % 4 == 0 else -4) + rng.randint(-4, 4)))
        main_notes.append((int(round(sb * PPQ)), int(round(db * PPQ)), p, v))

    counter_notes = []
    for sb, db, p in counter_spec:
        v = max(40, min(105, 74 + (5 if sb % 1 == 0.5 else -3) + rng.randint(-4, 4)))
        counter_notes.append((int(round(sb * PPQ)), int(round(db * PPQ)), p, v))

    # Bas desteği (vuruş 1'de tek nota, C minor: Cm - Ab - Fm - G/Cm)
    bas_notes = [
        (0 * bar, int(bar * 0.95), 36, 72 + rng.randint(-3, 3)),
        (1 * bar, int(bar * 0.95), 44, 68 + rng.randint(-3, 3)),
        (2 * bar, int(bar * 0.95), 41, 70 + rng.randint(-3, 3)),
        (3 * bar, int(bar * 0.45), 43, 74 + rng.randint(-3, 3)),
        (3 * bar + 2 * PPQ, int(bar * 0.45), 36, 66 + rng.randint(-3, 3)),
    ]

    # Metrik hesaplama: kontra onset'leri ana melodi sessizliğinde mi? Aynı onset oranı ne?
    main_starts = {s for s, _, _, _ in main_notes}
    in_gap = 0
    same_onset = 0
    for cs, _, _, _ in counter_notes:
        if cs in main_starts:
            same_onset += 1
        active_main = any(ms <= cs < ms + md for ms, md, _, _ in main_notes)
        if not active_main:
            in_gap += 1
    gap_ratio = in_gap / max(len(counter_notes), 1)
    same_ratio = same_onset / max(len(counter_notes), 1)

    tracks = [
        {"name": "Flute", "channel": 0, "notes": main_notes, "cc": [(0, 1, 84), (2 * bar, 1, 96)]},
        {"name": "Clarinet", "channel": 1, "notes": counter_notes, "cc": [(0, 1, 72), (2 * bar, 1, 82)]},
        {"name": "Sub Bass", "channel": 2, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 16,
        "seed": seed,
        "counter_notes": len(counter_notes),
        "in_gap_ratio": round(gap_ratio, 4),
        "same_onset_ratio": round(same_ratio, 4),
        "pass": (gap_ratio >= 0.70) and (same_ratio <= 0.25),
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_16_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_16(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=92.0)
    print(f"Kural 16 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Kural 6 — Senkoplu Off-Beat Groove ve Negatif Ritim (1. vuruş yerine 1.5 / 4.5 anticipation).
Parametreler: anticipation=1.5/4.5 vuruşları (ölçüldü), downbeat_orani <= %60 (ölçüldü).
Kabul testi: İlgili bölümde downbeat onset oranı <= %60; anticipation onset oranı >= %25;
lint_midi 0 hata.
Kullanım: python recipes/rule_06.py --seed 1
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


def build_rule_06(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # 8 ölçü (4/4): 1. ölçü 1. vuruşta nabız çapasını kurar (loop başı net),
    # ardından çoğu ölçüde downbeat boş bırakılıp 4.5 (önceki ölçünün son sekizliği) ve 1.5/2.5 anticipation çalar!
    chd_roots = [
        (36, [60, 63, 67]),
        (44, [60, 63, 68]),
        (41, [60, 65, 68]),
        (43, [59, 62, 67]),
    ]
    bas_notes, chd_notes = [], []
    beat_positions = []  # ölçü içi vuruş pozisyonları [0.0, 4.0)

    for b in range(8):
        t0 = b * bar
        bp, voic = chd_roots[b % 4]
        if b in (0, 4):
            # Çapa ölçüsü: beat 1.0 (downbeat), 1.5 (anticipation), 2.5, 3.5 (4.5 anticipation sonraki ölçü için)
            pattern = [(0.0, 0.45, 96), (1.5, 0.75, 88), (2.5, 0.75, 84), (3.5, 0.85, 94)]
        else:
            # Negatif ritim ölçüsü: beat 1.0 SESSİZ (önceki 3.5 bağlandı!), aksanlar 1.5, 2.5, 3.5!
            pattern = [(1.5, 0.75, 92), (2.5, 0.75, 84), (3.5, 0.85, 96)]
        for sb, db, vbase in pattern:
            st = t0 + int(round(sb * PPQ))
            dt = int(round(db * PPQ))
            # Son ölçünün 3.5 notası ölçü dışına taşmasın
            if b == 7 and sb == 3.5:
                dt = int(0.45 * PPQ)
            bas_notes.append((st, dt, bp, max(45, min(120, vbase + rng.randint(-4, 4)))))
            for vi, cp in enumerate(voic):
                chd_notes.append((st, int(dt * 0.85), cp, max(40, min(110, vbase - 12 + vi * 2 + rng.randint(-4, 4)))))
            beat_positions.append(sb)

    total_events = len(beat_positions)
    downbeats = sum(1 for x in beat_positions if abs(x - 0.0) < 1e-6)
    # 1.5 (0-indexed 1.5 = "2'den yarım önce" / 1.5 ve 3.5 = "4.5" bir sonraki 1. vuruşa anticipation)
    anticipations = sum(1 for x in beat_positions if abs(x - 1.5) < 1e-6 or abs(x - 3.5) < 1e-6 or abs(x - 0.5) < 1e-6)
    db_ratio = downbeats / max(total_events, 1)
    ant_ratio = anticipations / max(total_events, 1)

    tracks = [
        {"name": "Piano", "channel": 0, "notes": chd_notes, "cc": []},
        {"name": "Sub Bass", "channel": 1, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 6,
        "seed": seed,
        "total_groove_events": total_events,
        "downbeat_ratio": round(db_ratio, 4),
        "anticipation_ratio": round(ant_ratio, 4),
        "pass": (db_ratio <= 0.60) and (ant_ratio >= 0.25),
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_06_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_06(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=96.0)
    print(f"Kural 6 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

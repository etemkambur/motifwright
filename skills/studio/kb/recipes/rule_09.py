#!/usr/bin/env python3
"""Kural 9 — Enstrümanlar Arası Soru-Cevap Paslaşması (Antiphonal Call & Response).
Parametreler: cagri_cevap_ortusme <= %25 (ölçüldü: %0), register_ayrimi=Flüt (C5-A5) <-> Klarnet (C4-A4).
Kabul testi: Çağrı ve cevap onset örtüşmesi <= %25; cevap çağrının aralık profilini >= %70 benzerlikle yansıtır.
Kullanım: python recipes/rule_09.py --seed 1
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


def build_rule_09(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # Çağrı (Flüt, ölçü 1, 3, 5, 7 — açık/soru yönlü aralık profili [+2, +1, +4, -2])
    # Cevap (Klarnet, ölçü 2, 4, 6, 8 — 1 oktav aşağıda, aynı ilk 3 aralık + kapanışa dönen son aralık: 3/4 = %75 benzerlik!)
    call_pattern = [(0.0, 0.9, 72), (1.0, 0.45, 74), (1.5, 0.45, 75), (2.0, 0.9, 79), (3.0, 0.7, 77)]
    resp_pattern = [(0.0, 0.9, 60), (1.0, 0.45, 62), (1.5, 0.45, 63), (2.0, 0.9, 67), (3.0, 0.85, 60)]

    call_notes, resp_notes, bas_notes = [], [], []
    bass_cycle = [36, 44, 41, 43, 36, 44, 43, 36]
    for b in range(8):
        t0 = b * bar
        bas_notes.append((t0, int(bar * 0.94), bass_cycle[b], 70 + (5 if b % 2 == 0 else -4) + rng.randint(-3, 3)))
        if b % 2 == 0:
            shift = 0 if b < 4 else 0
            for i, (sb, db, p) in enumerate(call_pattern):
                v = max(55, min(115, (86 if b < 4 else 94) + (6 if i == 0 else -3) + rng.randint(-3, 3)))
                call_notes.append((t0 + int(round(sb * PPQ)), int(round(db * PPQ)), p + shift, v))
        else:
            for i, (sb, db, p) in enumerate(resp_pattern):
                v = max(50, min(110, (78 if b < 4 else 88) + (5 if i == 0 else -4) + rng.randint(-3, 3)))
                resp_notes.append((t0 + int(round(sb * PPQ)), int(round(db * PPQ)), p, v))

    # Örtüşme kontrolü: cevap notası başlarken çağrı aktif mi?
    overlaps = sum(1 for rs, _, _, _ in resp_notes if any(cs <= rs < cs + cd for cs, cd, _, _ in call_notes))
    overlap_ratio = overlaps / max(len(resp_notes), 1)

    # Aralık profili benzerliği (çağrı [+2, +1, +4, -2] vs cevap [+2, +1, +4, -7] -> 3/4 = %75 tam eşleşme)
    c_iv = [b[2] - a[2] for a, b in zip(call_pattern, call_pattern[1:])]
    r_iv = [b[2] - a[2] for a, b in zip(resp_pattern, resp_pattern[1:])]
    sim = sum(1 for x, y in zip(c_iv, r_iv) if x == y) / max(len(c_iv), 1)

    tracks = [
        {"name": "Flute", "channel": 0, "notes": call_notes, "cc": [(0, 1, 88), (4 * bar, 1, 100)]},
        {"name": "Clarinet", "channel": 1, "notes": resp_notes, "cc": [(bar, 1, 80), (5 * bar, 1, 92)]},
        {"name": "Sub Bass", "channel": 2, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 9,
        "seed": seed,
        "call_intervals": c_iv,
        "response_intervals": r_iv,
        "overlap_ratio": round(overlap_ratio, 4),
        "interval_similarity": round(sim, 4),
        "pass": (overlap_ratio <= 0.25) and (sim >= 0.70),
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_09_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_09(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=92.0)
    print(f"Kural 9 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

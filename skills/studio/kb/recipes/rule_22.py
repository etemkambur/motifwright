#!/usr/bin/env python3
"""Kural 22 — Kademeli Katman Soyma (Fade-out yerine her 4 ölçüde bir enstrüman çekme, OUTRO).
Parametreler: adim=her 4 ölçüde 1 katman (ölçüldü), sira=en yoğun -> en yalın (Drums -> Piano -> Sub -> Harp).
Kabul testi: Outro'da aktif iz sayısı her 4 ölçüde tam 1 azalır (4 -> 3 -> 2 -> 1); loop_modu=uygun_degil.
Kullanım: python recipes/rule_22.py --seed 1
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


def build_rule_22(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # 16 ölçülük lineer outro:
    # Ölçü 1-4:  4 iz aktif (Drums + Piano + Sub Bass + Harp)
    # Ölçü 5-8:  3 iz aktif (Drums çekildi -> Piano + Sub Bass + Harp)
    # Ölçü 9-12: 2 iz aktif (Piano çekildi -> Sub Bass + Harp)
    # Ölçü 13-16: 1 iz aktif (Sub Bass çekildi -> yalnızca kırılgan solo Harp sönerek biter)
    drm_n, pno_n, bas_n, hrp_n = [], [], [], []
    prog = [(36, [60, 63, 67]), (44, [60, 63, 68]), (41, [60, 65, 68]), (36, [60, 62, 67])]
    stage_active = []

    for b in range(16):
        t0 = b * bar
        stage = b // 4  # 0, 1, 2, 3
        bp, voic = prog[b % 4]
        active = 0

        # Katman 1 (en uzun kalan, en yalın): Harp kırık arpej
        arp_p = [60, 63, 67, 72] if b % 4 in (0, 3) else [60, 65, 68, 72]
        for ai, ap_p in enumerate(arp_p):
            v = max(32, 76 - stage * 10 + (4 if ai == 0 else -3) + rng.randint(-3, 3))
            hrp_n.append((t0 + ai * PPQ, int(0.85 * PPQ), ap_p, v))
        active += 1

        # Katman 2 (12. ölçü sonunda çıkar): Sub Bass
        if stage <= 2:
            bas_n.append((t0, int(bar * 0.94), bp, max(44, 84 - stage * 10) + rng.randint(-3, 3)))
            active += 1

        # Katman 3 (8. ölçü sonunda çıkar): Piano akor
        if stage <= 1:
            for vi, cp in enumerate(voic):
                pno_n.append((t0, int(bar * 0.90), cp, max(44, 78 - stage * 8 + vi) + rng.randint(-3, 3)))
            active += 1

        # Katman 4 (en yoğun, 4. ölçü sonunda ilk çıkar): Drums
        if stage == 0:
            for beat in range(4):
                drm_n.append((t0 + beat * PPQ, 180, 36 if beat in (0, 2) else 38, (96 if beat in (0, 2) else 88) + rng.randint(-4, 4)))
            active += 1

        if b % 4 == 0:
            stage_active.append(active)

    step_down = all(a - b == 1 for a, b in zip(stage_active, stage_active[1:]))
    tracks = [
        {"name": "Harp", "channel": 0, "notes": hrp_n, "cc": []},
        {"name": "Piano", "channel": 1, "notes": pno_n, "cc": []},
        {"name": "Sub Bass", "channel": 2, "notes": bas_n, "cc": []},
        {"name": "Drums", "channel": 9, "notes": drm_n, "cc": []},
    ]
    metrics = {
        "rule": 22,
        "seed": seed,
        "outro_bars": 16,
        "active_tracks_per_4bar_block": stage_active,
        "decreases_by_1_every_4bars": step_down,
        "loop_modu": "uygun_degil",
        "pass": step_down and stage_active == [4, 3, 2, 1],
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_22_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_22(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=92.0)
    print(f"Kural 22 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

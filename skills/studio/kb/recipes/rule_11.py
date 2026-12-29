#!/usr/bin/env python3
"""Kural 11 — Çıkarma Yöntemi & Negatif Alan (Dorukta davul/akor çekilip çıplak gerilim bırakma).
Parametreler: cekilen=ritim+akor (melodi+sub yüksek enerjide kalır), sure=2 ölçü (1-4 aralığı).
Kabul testi: Doruk bölümünde aktif iz sayısı >= 2 azalır (5 -> 2 iz), kalan izlerin dinamik enerjisi
çökmez (vel ortalama >= 100 korunur).
Kullanım: python recipes/rule_11.py --seed 1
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


def build_rule_11(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # 8 ölçü:
    # Ölçü 1-4: Yoğun tırmanış (5 aktif iz: Violin + Flute + Piano + Drums + Sub Bass)
    # Ölçü 5-6: DORUK ÇIKARMA ANI (Drums, Piano, Flute tamamen çekilir -> 5 - 3 = 2 aktif iz:
    #           yalnızca yüksek yoğunlukta solo Violin zirve + ağır Sub Bass!)
    # Ölçü 7-8: Tam 5 iz geri dönüş + çözüm
    vln_n, flt_n, pno_n, drm_n, bas_n = [], [], [], [], []
    prog = [(36, [60, 63, 67]), (44, [60, 63, 68]), (41, [60, 65, 68]), (43, [59, 62, 67])]
    active_per_bar = []
    vel_per_bar = []

    for b in range(8):
        t0 = b * bar
        bp, voic = prog[b % 4]
        is_subtract = b in (4, 5)
        bar_active = 0
        bar_vels = []

        # Sub Bass: her ölçüde güçlü temel (doruk çıkarmada daha da yoğun)
        bv = (114 if is_subtract else 102) + rng.randint(-3, 3)
        bas_n.append((t0, int(bar * 0.95), bp, bv))
        bar_active += 1
        bar_vels.append(bv)

        # Violin ana zirve melodisi: çıkarmada doruğa (+1 oktav, ff) çıkarak enerjiyi taşır!
        mel_p = [79, 80, 84, 82] if is_subtract else [67, 68, 72, 70]
        for mi, mp in enumerate(mel_p):
            mv = (118 if is_subtract else 100) + rng.randint(-3, 3)
            vln_n.append((t0 + mi * PPQ, int(0.92 * PPQ), mp, mv))
            bar_vels.append(mv)
        bar_active += 1

        if not is_subtract:
            # Çekilecek 3 katman: Piano, Flute, Drums (doğal dinamik dalgalanma + paralel 5'lisiz aranje)
            for vi, cp in enumerate(voic):
                pv = 82 + vi * 6 + (6 if b % 2 == 0 else -5) + rng.randint(-3, 3)
                pno_n.append((t0, int(bar * 0.90), cp, pv))
                bar_vels.append(pv)
            bar_active += 1

            # Flute ters/eğik hareketli üst armonik katman (Violin ile paralel 5'li yok, dinamik σ >= 5)
            flt_line = [75, 74, 72, 74] if b % 2 == 0 else [77, 75, 74, 75]
            for mi, mp in enumerate(flt_line):
                fv = 84 + (10 if mi == 0 else (-6 if mi == 3 else 2)) + rng.randint(-3, 3)
                flt_n.append((t0 + mi * PPQ, int(0.85 * PPQ), mp, fv))
                bar_vels.append(fv)
            bar_active += 1

            for beat in range(4):
                dv = (108 if beat in (0, 2) else 98) + rng.randint(-4, 4)
                drm_n.append((t0 + beat * PPQ, 180, 36 if beat in (0, 2) else 38, dv))
                bar_vels.append(dv)
            bar_active += 1

        active_per_bar.append(bar_active)
        vel_per_bar.append(round(sum(bar_vels) / len(bar_vels), 1))

    pre_tracks = active_per_bar[3]
    sub_tracks = active_per_bar[4]
    drop_tracks = pre_tracks - sub_tracks
    sub_vel_mean = (vel_per_bar[4] + vel_per_bar[5]) / 2.0

    tracks = [
        {"name": "Violin", "channel": 0, "notes": vln_n, "cc": [(0, 1, 96), (4 * bar, 1, 124)]},
        {"name": "Flute", "channel": 1, "notes": flt_n, "cc": [(0, 1, 90)]},
        {"name": "Piano", "channel": 2, "notes": pno_n, "cc": []},
        {"name": "Drums", "channel": 9, "notes": drm_n, "cc": []},
        {"name": "Sub Bass", "channel": 3, "notes": bas_n, "cc": []},
    ]
    metrics = {
        "rule": 11,
        "seed": seed,
        "active_tracks_per_bar": active_per_bar,
        "mean_velocity_per_bar": vel_per_bar,
        "tracks_removed_at_climax": drop_tracks,
        "subtract_section_mean_vel": round(sub_vel_mean, 1),
        "pass": (drop_tracks >= 2) and (sub_vel_mean >= 100.0),
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_11_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_11(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=104.0)
    print(f"Kural 11 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

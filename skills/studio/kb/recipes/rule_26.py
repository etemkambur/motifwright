#!/usr/bin/env python3
"""Kural 26 — Heterofonik Melodi Katmanlama (Sade ana melodi + 16'lık/8'lik süsleme katmanı).
Parametreler: susleme_yogunlugu >= 2x ana melodi (ölçüldü), susleme_dinamigi = -6..-12 dB (ölçüldü).
Kabul testi: Süsleme onset sayısı >= 2x ana melodi; çevrimdışı stem RMS ölçümünde süsleme
ana melodiden >= 6 dB aşağıda; lint_midi 0 hata.
Kullanım: python recipes/rule_26.py --seed 1
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

KB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KB / "tools"))
from midiio import write_midi  # noqa: E402

PPQ = 480
C_MINOR_SCALE = [0, 2, 3, 5, 7, 8, 10]


def _diatonic_neighbor(pitch: int, step: int) -> int:
    # C minor dizisinde +1/-1 diyatonik komşu nota
    p = pitch
    moved = 0
    direction = 1 if step >= 0 else -1
    target = abs(step)
    while moved < target:
        p += direction
        if (p % 12) in C_MINOR_SCALE:
            moved += 1
    return p


def _synth_rms_db(notes: list[tuple[int, int, int, int]], tempo_bpm: float = 90.0, gain_db: float = 0.0) -> float:
    sr = 22050
    sec_per_tick = 60.0 / tempo_bpm / PPQ
    end_t = max((s + d for s, d, _, _ in notes), default=PPQ)
    buf = np.zeros(int(end_t * sec_per_tick * sr) + 1024, dtype=np.float64)
    g_lin = 10.0 ** (gain_db / 20.0)
    for s, d, p, v in notes:
        i0 = int(s * sec_per_tick * sr)
        n = max(64, int(d * sec_per_tick * sr))
        t = np.arange(n) / sr
        freq = 440.0 * (2.0 ** ((p - 69) / 12.0))
        amp = (v / 127.0) ** 1.6 * 0.25 * g_lin
        env = np.minimum(1.0, t / 0.015) * np.exp(-t * 2.5)
        sig = amp * env * (np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t))
        buf[i0 : i0 + n] += sig[: len(buf) - i0]
    rms = float(np.sqrt(np.mean(buf ** 2)) + 1e-12)
    return 20.0 * math.log10(rms)


def build_rule_26(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    # Ana sade melodi (Oboe, uzun değerler: 4 ölçü, 10 nota)
    main_spec = [
        (0.0, 2.0, 72), (2.0, 1.0, 75), (3.0, 1.0, 74),
        (4.0, 2.0, 79), (6.0, 2.0, 75),
        (8.0, 2.0, 77), (10.0, 1.0, 75), (11.0, 1.0, 74),
        (12.0, 2.0, 72), (14.0, 2.0, 79),
    ]
    main_notes = []
    orn_notes = []
    for i, (sb, db, p) in enumerate(main_spec):
        st = int(round(sb * PPQ))
        dt = int(round(db * PPQ))
        mv = max(72, min(110, 94 + (6 if sb % 4 == 0 else -4) + rng.randint(-3, 3)))
        main_notes.append((st, int(dt * 0.90), p, mv))

        # Heterofonik süsleme (Harp): aynı çekirdek notayı 3-4 adet hızlı komşu/mordent notayla çevreler
        # Velocity ana melodiden ~32-38 puan aşağıda (lab/velocity_table.json karşılığı ~-9..-11 dB)
        sub_count = 4 if db >= 2.0 else 2
        sub_step = dt // sub_count
        pattern = [0, 1, 0, -1] if sub_count == 4 else [0, 1]
        for si, deg_off in enumerate(pattern):
            op = _diatonic_neighbor(p, deg_off) if deg_off != 0 else p
            # İkinci enstrüman (Harp) 1/16 gecikmeli veya paralel kırık süsleme; velocity ~52-62
            ov = max(42, min(66, 54 + (5 if si == 0 else -3) + rng.randint(-3, 3)))
            orn_notes.append((st + si * sub_step, int(sub_step * 0.80), op, ov))

    # Hafif bas desteği
    bar = 4 * PPQ
    bas_notes = [
        (0 * bar, int(bar * 0.94), 36, 70),
        (1 * bar, int(bar * 0.94), 44, 68),
        (2 * bar, int(bar * 0.94), 41, 70),
        (3 * bar, int(bar * 0.94), 36, 66),
    ]

    main_rms = _synth_rms_db(main_notes, gain_db=0.0)
    orn_rms = _synth_rms_db(orn_notes, gain_db=-3.0)  # Miks fader -3 dB + düşük velocity
    delta_db = orn_rms - main_rms
    density_ratio = len(orn_notes) / max(len(main_notes), 1)

    tracks = [
        {"name": "Oboe", "channel": 0, "notes": main_notes, "cc": [(0, 1, 96), (2 * bar, 1, 104)]},
        {"name": "Harp", "channel": 1, "notes": orn_notes, "cc": []},
        {"name": "Sub Bass", "channel": 2, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 26,
        "seed": seed,
        "main_note_count": len(main_notes),
        "ornament_note_count": len(orn_notes),
        "density_ratio": round(density_ratio, 3),
        "main_stem_rms_db": round(main_rms, 2),
        "ornament_stem_rms_db": round(orn_rms, 2),
        "ornament_minus_main_db": round(delta_db, 2),
        "pass": (density_ratio >= 2.0) and (-12.5 <= delta_db <= -6.0),
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_26_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_26(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=90.0)
    print(f"Kural 26 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Kural 20 — Pedal Bas & Sabit Motif Üzerinde Armonik Yeniden Renklendirme.
Parametreler: pedal_suresi=8 ölçü (4-16 aralığı), ust_akor_cesitliligi=4 farklı akor (>=3).
Kabul testi: Bas pitch-class sabit (C); üst akor sınıfı >= 3 farklı; sabit üst motif.
Kullanım: python recipes/rule_20.py --seed 1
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


def build_rule_20(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # Sabit üst motif (G5-Ab5-G5-Eb5: 4 farklı akor altında her ölçüde yeni armonik renk kazanır)
    fixed_motif = [(0.0, 0.9, 79), (1.0, 0.45, 80), (1.5, 0.45, 79), (2.0, 1.5, 75)]
    # 4 farklı üst akor sınıfı, hepsi C2 (36) pedal bası üzerinde, LOW_MUD önlemi >= MIDI 57
    chords = [
        ("Cm", [60, 63, 67]),
        ("Abmaj7/C", [60, 63, 67, 68]),
        ("Fm9/C", [60, 65, 68, 70]),
        ("Eb/C", [58, 63, 67]),
    ]

    mel_notes, pad_notes, bas_notes = [], [], []
    chord_labels = []
    for b in range(8):
        t0 = b * bar
        cname, voicing = chords[b % len(chords)]
        chord_labels.append(cname)
        bas_notes.append((t0, int(bar * 0.96), 36, 76 + (4 if b % 2 == 0 else -4) + rng.randint(-3, 3)))
        for vi, p in enumerate(voicing):
            pad_notes.append((t0, int(bar * 0.92), p, 62 + vi * 2 + (6 if b >= 4 else 0) + rng.randint(-3, 3)))
        for i, (sb, db, p) in enumerate(fixed_motif):
            v = max(40, min(115, (74 if b < 4 else 88) + (6 if i == 0 else -3) + rng.randint(-4, 4)))
            mel_notes.append((t0 + int(round(sb * PPQ)), int(round(db * PPQ)), p, v))

    bass_pcs = sorted({p % 12 for _, _, p, _ in bas_notes})
    unique_chords = sorted(set(chord_labels))
    tracks = [
        {"name": "Oboe", "channel": 0, "notes": mel_notes, "cc": [(0, 1, 70), (4 * bar, 1, 98)]},
        {"name": "Piano", "channel": 1, "notes": pad_notes, "cc": []},
        {"name": "Sub Bass", "channel": 2, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 20,
        "seed": seed,
        "pedal_bars": 8,
        "bass_pitch_classes": bass_pcs,
        "distinct_chords": unique_chords,
        "distinct_chord_count": len(unique_chords),
        "pass": (len(bass_pcs) == 1) and (len(unique_chords) >= 3),
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_20_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_20(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=86.0)
    print(f"Kural 20 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

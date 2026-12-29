#!/usr/bin/env python3
"""Kural 25 — Asılı Kalan Çözülmemiş Armoni (sus2, sus4, add9, maj7#11).
Parametreler: akor_sinifi=sus2|sus4|add9|maj7#11 (teorik), sonuc=tonik çözülmesi ertelenir.
Kabul testi: Hedef bölümün son akoru sus2/sus4/add9/maj7#11 sınıflarından (Cm -> Abmaj7 -> Fm9 -> Csus2);
oyun loop dikişinde 1. ölçüdeki Cm'ye yumuşak bağlanır.
Kullanım: python recipes/rule_25.py --seed 1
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

SUSPENDED_TEMPLATES = {
    "sus2": {0, 2, 7},
    "sus4": {0, 5, 7},
    "add9": {0, 2, 4, 7},
    "madd9": {0, 2, 3, 7},
    "maj7#11": {0, 4, 6, 7, 11},
}


def classify_suspended(pitches: list[int], root_pc: int) -> str | None:
    rel = {(p - root_pc) % 12 for p in pitches}
    for name, tmpl in SUSPENDED_TEMPLATES.items():
        if rel == tmpl:
            return name
    return None


def build_rule_25(seed: int = 1, chord_type: str = "sus2") -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # 4 ölçü C minor: Cm -> Abmaj7 -> Fm -> Csus2 (veya seçilen asılı sınıf, 3'lü ertelenir!)
    end_voicings = {
        "sus2": (36, [60, 62, 67], [74, 72, 74]),       # C-D-G (3'lü Eb yok -> açık/asılı)
        "sus4": (36, [60, 65, 67], [77, 74, 77]),       # C-F-G (4->3 beklentisi askıda)
        "madd9": (36, [60, 63, 67, 74], [74, 75, 74]),  # C-Eb-G-D
        "maj7#11": (44, [60, 63, 67, 74], [74, 72, 74]),# Abmaj7#11 (Ab-C-Eb-G-D)
    }
    ebass, evoic, emel = end_voicings.get(chord_type, end_voicings["sus2"])
    end_root = ebass % 12

    prog = [
        (36, [60, 63, 67], [72, 74, 75, 72]),
        (44, [60, 63, 68], [75, 74, 72]),
        (41, [60, 65, 68], [77, 75, 72]),
        (ebass, evoic, emel),
    ]

    mel_notes, chd_notes, bas_notes = [], [], []
    for bi, (bp, voic, mline) in enumerate(prog):
        t0 = bi * bar
        is_end = (bi == len(prog) - 1)
        bas_notes.append((t0, int(bar * 0.96), bp, (66 if is_end else 76) + rng.randint(-3, 3)))
        for vi, p in enumerate(voic):
            chd_notes.append((t0, int(bar * (0.98 if is_end else 0.90)), p, (62 if is_end else 70) + vi * 2 + rng.randint(-3, 3)))
        step = bar // len(mline)
        for mi, mp in enumerate(mline):
            v = max(40, min(115, (72 if is_end else 84) + (5 if mi == 0 else -5) + rng.randint(-3, 3)))
            dur = int(step * (0.95 if is_end and mi == len(mline) - 1 else 0.85))
            mel_notes.append((t0 + mi * step, dur, mp, v))

    last_bar_pitches = [bp for _, _, bp, _ in bas_notes[-1:]] + [p for t, _, p, _ in chd_notes if t >= 3 * bar] + [p for t, _, p, _ in mel_notes if t >= 3 * bar]
    detected = classify_suspended(last_bar_pitches, end_root)
    tracks = [
        {"name": "Piano", "channel": 0, "notes": chd_notes, "cc": [(0, 64, 127), (bar - 20, 64, 0), (bar, 64, 127), (2 * bar - 20, 64, 0), (2 * bar, 64, 127), (3 * bar - 20, 64, 0), (3 * bar, 64, 127)]},
        {"name": "Flute", "channel": 1, "notes": mel_notes, "cc": [(0, 1, 82), (3 * bar, 1, 62)]},
        {"name": "Sub Bass", "channel": 2, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 25,
        "seed": seed,
        "target_chord_class": chord_type,
        "detected_final_class": detected,
        "final_pitches_pc": sorted({p % 12 for p in last_bar_pitches}),
        "pass": detected in SUSPENDED_TEMPLATES,
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--type", choices=["sus2", "sus4", "madd9", "maj7#11"], default="sus2")
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_25_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_25(seed=a.seed, chord_type=a.type)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=88.0)
    print(f"Kural 25 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

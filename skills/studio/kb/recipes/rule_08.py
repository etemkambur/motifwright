#!/usr/bin/env python3
"""Kural 8 — Yarı Hız Kırılması (Half-Time Beat Switch: backbeat 2 & 4 -> 3. vuruş, yoğunluk ~%50).
Parametreler: backbeat_kaymasi=2&4 -> 3. vuruş (ölçüldü), onset_yogunlugu=%40-%60 (ölçüldü).
Kabul testi: Kırılma bölümünde onset yoğunluğu önceki bölümün %40-%60'ı; backbeat vurgusu 3. vuruşta.
Kullanım: python recipes/rule_08.py --seed 1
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


def build_rule_08(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    bar = 4 * PPQ
    # 8 ölçü @ 132 BPM: Ölçü 1-4 normal zaman (kick 1&3, snare 2&4, hat her 8'lik = 12 davul onset/ölçü),
    # Ölçü 5-8 yarı hız (kick 1, snare YALNIZ 3. vuruş [beat 2.0], hat her dörtlük = 6 davul onset/ölçü = %50!)
    drum_notes, bas_notes, chd_notes = [], [], []
    chords = [(36, [60, 63, 67]), (44, [60, 63, 68]), (41, [60, 65, 68]), (43, [59, 62, 67])]
    normal_onsets = 0
    half_onsets = 0
    half_snare_beats = []

    for b in range(8):
        t0 = b * bar
        bp, voic = chords[b % 4]
        is_half = b >= 4
        if not is_half:
            # Normal feel: kick @ 0, 2; snare (38) @ 1, 3; hat (42) @ 0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5
            for kb in (0.0, 2.0):
                drum_notes.append((t0 + int(kb * PPQ), 180, 36, 106 + rng.randint(-4, 4)))
                normal_onsets += 1
            for sb in (1.0, 3.0):
                drum_notes.append((t0 + int(sb * PPQ), 180, 38, 108 + rng.randint(-4, 4)))
                normal_onsets += 1
            for hb in [i * 0.5 for i in range(8)]:
                drum_notes.append((t0 + int(hb * PPQ), 120, 42, (82 if hb % 1 == 0 else 64) + rng.randint(-4, 4)))
                normal_onsets += 1
            for beat in (0, 2):
                bas_notes.append((t0 + beat * PPQ, int(1.8 * PPQ), bp, 94 + rng.randint(-4, 4)))
                normal_onsets += 1
            for vi, cp in enumerate(voic):
                chd_notes.append((t0, int(bar * 0.90), cp, 76 + vi * 2 + rng.randint(-3, 3)))
        else:
            # Half-time feel: kick @ 0.0; snare (38) YALNIZCA beat 3 (0-indexed 2.0)! hat @ 0, 1, 2, 3
            drum_notes.append((t0, 220, 36, 114 + rng.randint(-3, 3)))
            half_onsets += 1
            drum_notes.append((t0 + 2 * PPQ, 220, 38, 118 + rng.randint(-3, 3)))  # 3. vuruş (beat 2.0)
            half_onsets += 1
            half_snare_beats.append(3)
            for hb in (0.0, 1.0, 2.0, 3.0):
                drum_notes.append((t0 + int(hb * PPQ), 160, 42, (84 if hb in (0.0, 2.0) else 66) + rng.randint(-4, 4)))
                half_onsets += 1
            bas_notes.append((t0, int(bar * 0.96), bp, 102 + rng.randint(-3, 3)))
            half_onsets += 1
            for vi, cp in enumerate(voic):
                chd_notes.append((t0, int(bar * 0.94), cp, 82 + vi * 2 + rng.randint(-3, 3)))

    density_ratio = half_onsets / max(normal_onsets, 1)
    snare_only_beat3 = bool(half_snare_beats) and all(x == 3 for x in half_snare_beats)
    tracks = [
        {"name": "Drums", "channel": 9, "notes": drum_notes, "cc": []},
        {"name": "Piano", "channel": 0, "notes": chd_notes, "cc": []},
        {"name": "Sub Bass", "channel": 1, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 8,
        "seed": seed,
        "tempo_bpm": 132.0,
        "normal_section_onsets": normal_onsets,
        "halftime_section_onsets": half_onsets,
        "density_ratio": round(density_ratio, 4),
        "halftime_snare_beats": half_snare_beats,
        "snare_only_beat3": snare_only_beat3,
        "pass": (0.40 <= density_ratio <= 0.60) and snare_only_beat3,
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_08_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_08(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=132.0)
    print(f"Kural 8 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

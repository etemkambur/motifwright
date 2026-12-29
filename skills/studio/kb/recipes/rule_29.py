#!/usr/bin/env python3
"""Kural 29 — Tek Ölçülük Metrik Kırılma (4/4 akışı içinde 5. ölçüde tek bir 3/4 geçiş ölçüsü).
Parametreler: olcu=3/4 (veya 5/4), sikligi=9 ölçüde 1 (8-16 ölçüde <= 1).
Kabul testi: MIDI time_sigs meta olaylarında [(0, 4, 4), (7680, 3, 4), (9120, 4, 4)] geçiş ölçüsü
bulunur ve hemen 4/4'e döner; lint_midi 0 hata.
Kullanım: python recipes/rule_29.py --seed 1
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
from midiio import read_midi, write_midi  # noqa: E402

PPQ = 480


def build_rule_29(seed: int = 1, break_num: int = 3) -> tuple[list[dict], list[tuple[int, int, int]], dict]:
    rng = random.Random(seed)
    # 9 ölçü: 1-4 (4/4) -> 5 (tek ölçülük kırılma: 3/4 veya 5/4) -> 6-9 (4/4'e dönüş)
    bar_beats_list = [4, 4, 4, 4, break_num, 4, 4, 4, 4]
    prog = [
        (36, [60, 63, 67], [72, 74, 75, 72]),
        (44, [60, 63, 68], [75, 74, 72, 75]),
        (41, [60, 65, 68], [77, 75, 74, 72]),
        (43, [59, 62, 67], [71, 74, 72, 74]),
    ]

    pno_n, bas_n, mel_n, drm_n = [], [], [], []
    time_sig_changes: list[tuple[int, int, int]] = [(0, 4, 4)]
    tick = 0
    for bi, n_beats in enumerate(bar_beats_list):
        if bi == 4:
            time_sig_changes.append((tick, break_num, 4))
        elif bi == 5:
            time_sig_changes.append((tick, 4, 4))

        bar_t = n_beats * PPQ
        bp, voic, mline = prog[bi % 4]
        is_break = (bi == 4)
        bas_n.append((tick, int(bar_t * 0.94), bp, (96 if is_break else 82) + rng.randint(-3, 3)))
        for vi, cp in enumerate(voic):
            pno_n.append((tick, int(bar_t * 0.90), cp, (82 if is_break else 70) + vi * 3 + rng.randint(-3, 3)))
        for k in range(n_beats):
            mp = mline[k % len(mline)] + (0 if not is_break else 0)
            mv = max(55, min(115, (96 if is_break else 84) + (8 if k == 0 else -4) + rng.randint(-3, 3)))
            mel_n.append((tick + k * PPQ, int(0.86 * PPQ), mp, mv))
            # Davul: 1. vuruş kick, kırılma ölçüsünde son vuruş keskin snare fill
            dp = 36 if k == 0 else (38 if (k == n_beats - 1 and is_break) or k == 2 else 42)
            drm_n.append((tick + k * PPQ, 160, dp, (108 if k == 0 else 86) + rng.randint(-4, 4)))
        tick += bar_t

    tracks = [
        {"name": "Violin", "channel": 0, "notes": mel_n, "cc": [(0, 1, 82), (4 * 4 * PPQ, 1, 108), ((4 * 4 + break_num) * PPQ, 1, 90)]},
        {"name": "Piano", "channel": 1, "notes": pno_n, "cc": []},
        {"name": "Sub Bass", "channel": 2, "notes": bas_n, "cc": []},
        {"name": "Drums", "channel": 9, "notes": drm_n, "cc": []},
    ]
    return tracks, time_sig_changes, {"rule": 29, "seed": seed, "total_bars": len(bar_beats_list), "break_bar": 5, "break_meter": f"{break_num}/4"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--break-num", type=int, choices=[3, 5], default=3)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_29_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, ts_changes, metrics = build_rule_29(seed=a.seed, break_num=a.break_num)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=104.0, time_sig_changes=ts_changes)

    # Round-trip doğrulama: midiio.read_midi gerçekten 4/4 -> 3/4 -> 4/4 okuyor mu?
    mf = read_midi(out)
    sig_seq = [(n, d) for _, n, d in sorted(mf.time_sigs)]
    metrics.update({
        "time_sigs_read": mf.time_sigs,
        "has_break_and_return_4_4": len(sig_seq) == 3 and sig_seq[0] == (4, 4) and sig_seq[1] == (a.break_num, 4) and sig_seq[2] == (4, 4),
    })
    metrics["pass"] = metrics["has_break_and_return_4_4"]
    print(f"Kural 29 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

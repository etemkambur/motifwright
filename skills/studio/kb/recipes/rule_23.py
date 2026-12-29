#!/usr/bin/env python3
"""Kural 23 — Poliritmik & Polimetrik Döngü Çarpışması (5:4 polimetre — EKOK(5,4)=20 vuruş = 5 ölçü).
Parametreler: kalipler=5:4 (3+3+2, 5:4, 7:4, 3:2), yeniden_hizalanma=20 vuruş (tam 5 ölçü sonunda buluşma).
Kabul testi: Onset otokorelasyonunda hedef periyotlar (4 ve 5 vuruş) zirve verir; döngüler ortak
noktada (tick 0 ve tick 9600) tam hizalanır; lint_midi 0 hata.
Kullanım: python recipes/rule_23.py --seed 1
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

KB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KB / "tools"))
from midiio import write_midi  # noqa: E402

PPQ = 480


def _autocorr_at_lag(grid: list[float], lag: int) -> float:
    n = len(grid)
    if lag <= 0 or lag >= n:
        return 0.0
    num = sum(grid[i] * grid[i + lag] for i in range(n - lag))
    den = sum(grid[i] * grid[i] for i in range(n - lag)) + 1e-12
    return num / den


def build_rule_23(seed: int = 1) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    # 5:4 polimetre: EKOK(5, 4) = 20 vuruş = 5 tam 4/4 ölçüsü!
    # Katman A (Sub Bass + Drums): 4 vuruşluk döngü × 5 tekrar (toplam 20 vuruş) + 6. ölçüde hizalanma kapanışı (4 vuruş)
    # Katman B (Marimba): 5 vuruşluk melodik döngü × 4 tekrar (toplam 20 vuruş) -> tam 20. vuruşta (ölçü 6.1) buluşur!
    lcm_beats = math.lcm(5, 4)  # 20
    total_beats = lcm_beats + 4  # 24 vuruş = 6 ölçü (6. ölçü ortak çözüm)

    five_cell = [(0, 60, 102), (1, 63, 78), (2, 67, 86), (3, 72, 92), (4, 67, 74)]  # 5 vuruşluk hücre (0. vuruş vurgulu)
    mar_notes, bas_notes, drm_notes = [], [], []

    # 5-vuruşluk katman (4 tam döngü = 20 vuruş)
    mar_accents = [0.0] * total_beats
    for rep in range(4):
        for off, p, vbase in five_cell:
            bt = rep * 5 + off
            v = max(50, min(120, vbase + rng.randint(-3, 3)))
            mar_notes.append((bt * PPQ, int(0.82 * PPQ), p, v))
            mar_accents[bt] = 1.0 if off == 0 else 0.35
    # 6. ölçü ortak buluşma kapanışı (vuruş 20)
    mar_notes.append((20 * PPQ, int(3.6 * PPQ), 60, 108))
    mar_accents[20] = 1.0

    # 4-vuruşluk katman (5 tam döngü = 20 vuruş + 6. ölçü buluşma)
    bas_accents = [0.0] * total_beats
    bass_roots = [36, 44, 41, 43, 36, 36]
    for bar in range(6):
        bt0 = bar * 4
        bp = bass_roots[bar]
        bas_notes.append((bt0 * PPQ, int(3.8 * PPQ), bp, (104 if bar in (0, 5) else 88) + rng.randint(-3, 3)))
        bas_accents[bt0] = 1.0
        for sub in range(4):
            bt = bt0 + sub
            if sub == 0:
                drm_notes.append((bt * PPQ, 180, 36, 106 + rng.randint(-3, 3)))
            elif sub == 2:
                drm_notes.append((bt * PPQ, 180, 38, 94 + rng.randint(-3, 3)))
            else:
                drm_notes.append((bt * PPQ, 120, 42, 72 + rng.randint(-3, 3)))
            if sub != 0:
                bas_accents[bt] = 0.25

    ac_mar_5 = _autocorr_at_lag(mar_accents[:lcm_beats], 5)
    ac_mar_4 = _autocorr_at_lag(mar_accents[:lcm_beats], 4)
    ac_bas_4 = _autocorr_at_lag(bas_accents[:lcm_beats], 4)
    ac_bas_5 = _autocorr_at_lag(bas_accents[:lcm_beats], 5)

    # Ortak hizalanma noktaları (tick 0 ve tick 20 * PPQ = 9600)
    mar_starts = {n[0] for n in mar_notes if n[3] >= 95}
    bas_starts = {n[0] for n in bas_notes}
    aligned_ticks = sorted(mar_starts & bas_starts)

    tracks = [
        {"name": "Marimba", "channel": 0, "notes": mar_notes, "cc": []},
        {"name": "Sub Bass", "channel": 1, "notes": bas_notes, "cc": []},
        {"name": "Drums", "channel": 9, "notes": drm_notes, "cc": []},
    ]
    metrics = {
        "rule": 23,
        "seed": seed,
        "ratio": "5:4",
        "lcm_beats": lcm_beats,
        "marimba_autocorr_lag5": round(ac_mar_5, 4),
        "marimba_autocorr_lag4": round(ac_mar_4, 4),
        "bass_autocorr_lag4": round(ac_bas_4, 4),
        "bass_autocorr_lag5": round(ac_bas_5, 4),
        "aligned_accent_ticks": aligned_ticks,
        "realigned_at_lcm": (0 in aligned_ticks) and (lcm_beats * PPQ in aligned_ticks),
        "pass": (ac_mar_5 > ac_mar_4) and (ac_bas_4 > ac_bas_5) and (lcm_beats * PPQ in aligned_ticks),
    }
    return tracks, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_23_seed{a.seed}.mid"
    out.parent.mkdir(parents=True, exist_ok=True)
    tracks, metrics = build_rule_23(seed=a.seed)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=108.0)
    print(f"Kural 23 MIDI: {out}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

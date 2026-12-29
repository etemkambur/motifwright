#!/usr/bin/env python3
"""Kural 7 — Dramatik Dinamik Uçurumlar (Sessizlikten / Fısıltıdan Tam Kadroya).
Parametreler: enerji_atlamasi >= 8 dB ardışık ölçüde (ölçüldü), true_peak <= -1.0 dBTP (ölçüldü).
Kabul testi: measure.py energy_per_bar ardışık ölçülerde >= 8 dB sıçrama; true_peak_dbtp <= -1.0.
Kullanım: python recipes/rule_07.py --seed 1
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import random
import sys
import wave
from pathlib import Path

import numpy as np

KB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KB / "tools"))
import measure  # noqa: E402
from midiio import write_midi  # noqa: E402

PPQ = 480


def _write_wav(path: Path, stereo: np.ndarray, sr: int = 44100) -> None:
    # -1.2 dBTP güvenli tavan (yumuşak tanh limiter + tepe ölçekleme)
    lim = np.tanh(stereo * 1.15) / np.tanh(1.15)
    peak = float(np.max(np.abs(lim))) + 1e-12
    target = 10.0 ** (-1.3 / 20.0)
    if peak > target:
        lim = lim * (target / peak)
    pcm = (np.clip(lim, -0.99, 0.99) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def build_rule_07(seed: int = 1) -> tuple[list[dict], np.ndarray, int, dict]:
    rng = random.Random(seed)
    bpm = 96.0
    sr = 44100
    bar_t = 4 * PPQ
    bar_s = 60.0 / bpm * 4.0  # 2.50 sn

    # 8 ölçü: Ölçü 1-4 kırılgan fısıltı (yalnız Piano pp, vel ~36-44),
    # Ölçü 5-8 tam kadro patlaması (Sub Bass + Piano + Violin + Flute, vel ~108-120)
    piano_notes, bas_notes, vln_notes, flt_notes = [], [], [], []
    prog = [
        (36, [60, 63, 67], [72, 74, 75, 72]),
        (44, [60, 63, 68], [75, 74, 72, 68]),
        (41, [60, 65, 68], [77, 75, 74, 72]),
        (43, [59, 62, 67], [71, 74, 72, 74]),
    ]
    for b in range(8):
        t0 = b * bar_t
        bp, voic, mline = prog[b % 4]
        is_climax = b >= 4
        if not is_climax:
            for vi, p in enumerate(voic):
                piano_notes.append((t0 + vi * 240, int(bar_t * 0.7), p, 36 + vi * 2 + rng.randint(-3, 3)))
        else:
            for hit in range(2):
                bas_notes.append((t0 + hit * 2 * PPQ, int(1.9 * PPQ), bp, 114 + (4 if hit == 0 else -6) + rng.randint(-3, 3)))
                for vi, p in enumerate(voic):
                    piano_notes.append((t0 + hit * 2 * PPQ, int(1.85 * PPQ), p, 108 + vi + (4 if hit == 0 else -5) + rng.randint(-3, 3)))
            for mi, mp in enumerate(mline):
                acc = 6 if mi == 0 else (-8 if mi == 3 else (2 if mi == 2 else -4))
                vln_notes.append((t0 + mi * PPQ, int(0.9 * PPQ), mp, min(124, 114 + acc + rng.randint(-2, 2))))
                flt_notes.append((t0 + mi * PPQ, int(0.88 * PPQ), mp + 12, min(122, 110 + acc + rng.randint(-2, 2))))

    # Çevrimdışı WAV sentezi (ölçü 1-4 ≈ -31 dBFS; ölçü 5-8 ≈ -13 dBFS -> ~18 dB sıçrama, TP <= -1.2 dBTP)
    n_tot = int(round(8 * bar_s * sr))
    t = np.arange(n_tot) / sr
    bar_n = int(round(bar_s * sr))
    split = 4 * bar_n
    mono = np.zeros(n_tot, dtype=np.float64)
    # Sessiz yarı (ölçü 1-4): yumuşak orta kayıt sinüs-piyano
    t1 = t[:split]
    mono[:split] = 0.045 * (np.sin(2 * np.pi * 261.63 * t1) + 0.5 * np.sin(2 * np.pi * 311.13 * t1) + 0.3 * np.sin(2 * np.pi * 392.0 * t1))
    # Doruk yarı (ölçü 5-8): tam kadro bas + orta + üst oktav harmonikler
    t2 = t[split:]
    climax = 0.38 * (
        np.sin(2 * np.pi * 65.41 * t2)
        + 0.75 * np.sin(2 * np.pi * 130.81 * t2)
        + 0.60 * np.sin(2 * np.pi * 261.63 * t2)
        + 0.50 * np.sin(2 * np.pi * 523.25 * t2)
        + 0.35 * np.sin(2 * np.pi * 1046.5 * t2)
    )
    climax[: int(0.01 * sr)] *= np.linspace(0.0, 1.0, int(0.01 * sr))
    mono[split:] = climax
    stereo = np.stack([mono, mono], axis=1)

    tracks = [
        {"name": "Piano", "channel": 0, "notes": piano_notes, "cc": []},
        {"name": "Violin", "channel": 1, "notes": vln_notes, "cc": [(4 * bar_t, 1, 120)]},
        {"name": "Flute", "channel": 2, "notes": flt_notes, "cc": [(4 * bar_t, 1, 118)]},
        {"name": "Sub Bass", "channel": 3, "notes": bas_notes, "cc": []},
    ]
    return tracks, stereo, sr, {"rule": 7, "seed": seed, "bpm": bpm}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out_mid = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_07_seed{a.seed}.mid"
    out_wav = out_mid.with_suffix(".wav")
    out_mid.parent.mkdir(parents=True, exist_ok=True)
    tracks, stereo, sr, metrics = build_rule_07(seed=a.seed)
    write_midi(out_mid, tracks, ppq=PPQ, tempo_bpm=metrics["bpm"])
    _write_wav(out_wav, stereo, sr=sr)
    rep = measure.analyze(out_wav, bpm=metrics["bpm"])
    epb = [float(x) for x in rep.get("energy_per_bar_dbfs", [])]
    jumps = [round(float(b - a), 2) for a, b in zip(epb, epb[1:])]
    max_jump = float(max(jumps)) if jumps else 0.0
    tp = float(rep["true_peak_dbtp"])
    metrics.update({
        "energy_per_bar_db": epb,
        "max_adjacent_bar_jump_db": max_jump,
        "true_peak_dbtp": tp,
        "lra_lu": float(rep["lra_lu"]),
        "pass": bool((max_jump >= 8.0) and (tp <= -1.0)),
    })
    print(f"Kural 7 MIDI/WAV: {out_mid} / {out_wav}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

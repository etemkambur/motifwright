#!/usr/bin/env python3
"""Kural 3 — Ağır Gövdeli Sub-Bass ile Kırılgan Üst Melodi Kontrastı.
Parametreler: melodi >= C5 (MIDI 72, >=523 Hz), sub < 80 Hz (MIDI 36-41, mono kilitli),
250-800 Hz orta bant seyrek (spektral çukur).
Kabul testi: measure.py bands_pct iki uç yığın (sub+low ve mid/high) + lowmid çukuru;
low140_side_to_mid_db <= -20 dB.
Kullanım: python recipes/rule_03.py --seed 1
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
    clipped = np.clip(stereo, -0.99, 0.99)
    pcm = (clipped * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def build_rule_03(seed: int = 1) -> tuple[list[dict], np.ndarray, int, dict]:
    rng = random.Random(seed)
    bpm = 84.0
    bar = 4 * PPQ
    # Sub Bass: C1/C2 bölgesi (< 80 Hz: C2=36 [65.4 Hz], Ab1=32 [51.9 Hz], F1=29 [43.65 Hz], G1=31 [49.0 Hz])
    sub_pitches = [36, 32, 29, 31]
    bas_notes = [(i * bar, int(bar * 0.96), p, 102 + rng.randint(-4, 4)) for i, p in enumerate(sub_pitches)]

    # Kırılgan üst melodi: C6-G6 (MIDI 84-91, 1046-1568 Hz — 250-800 Hz orta bant tamamen boş!)
    mel_spec = [
        (0.0, 1.5, 84), (2.0, 0.8, 86), (3.0, 0.8, 87),
        (4.0, 2.0, 91), (6.5, 1.2, 87),
        (8.0, 1.5, 89), (10.0, 1.5, 87),
        (12.0, 1.5, 86), (14.0, 1.8, 84),
    ]
    mel_notes = []
    for sb, db, p in mel_spec:
        v = max(48, min(92, 66 + (6 if sb % 4 == 0 else -4) + rng.randint(-3, 3)))
        mel_notes.append((int(round(sb * PPQ)), int(round(db * PPQ)), p, v))

    # Çevrimdışı akustik doğrulama WAV'ı (tam mono sub < 80 Hz + hafif stereo kırılgan üst melodi > 1 kHz)
    sr = 44100
    sec_per_tick = 60.0 / bpm / PPQ
    n_tot = int(round(4 * bar * sec_per_tick * sr)) + 4410
    L = np.zeros(n_tot, dtype=np.float64)
    R = np.zeros(n_tot, dtype=np.float64)

    for s, d, p, v in bas_notes:
        i0 = int(s * sec_per_tick * sr)
        n = int(d * sec_per_tick * sr)
        tt = np.arange(n) / sr
        f0 = 440.0 * (2.0 ** ((p - 69) / 12.0))
        env = np.minimum(1.0, tt / 0.04) * np.minimum(1.0, (tt[-1] - tt) / 0.04)
        # Saf mono sub (< 80 Hz): L == R -> low140_side_to_mid_db <= -60 dB!
        sub_sig = 0.34 * env * (np.sin(2 * np.pi * f0 * tt) + 0.12 * np.sin(4 * np.pi * f0 * tt))
        L[i0 : i0 + n] += sub_sig
        R[i0 : i0 + n] += sub_sig

    for s, d, p, v in mel_notes:
        i0 = int(s * sec_per_tick * sr)
        n = int(d * sec_per_tick * sr)
        tt = np.arange(n) / sr
        f0 = 440.0 * (2.0 ** ((p - 69) / 12.0))  # 1046 - 1568 Hz
        env = np.minimum(1.0, tt / 0.015) * np.exp(-tt * 0.9)
        amp = 0.36 * (v / 90.0)
        # Hafif stereo üst parıltı (1 kHz+ bölgede, 140 Hz altı tamamen temiz)
        L[i0 : i0 + n] += amp * env * (np.sin(2 * np.pi * f0 * tt) + 0.45 * np.sin(4 * np.pi * f0 * tt))
        R[i0 : i0 + n] += amp * env * (np.sin(2 * np.pi * f0 * tt + 0.35) + 0.45 * np.sin(4 * np.pi * f0 * tt + 0.6))

    stereo = np.stack([L, R], axis=1)
    tracks = [
        {"name": "Piano", "channel": 0, "notes": mel_notes, "cc": []},
        {"name": "Sub Bass", "channel": 1, "notes": bas_notes, "cc": []},
    ]
    return tracks, stereo, sr, {"rule": 3, "seed": seed}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out_mid = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_03_seed{a.seed}.mid"
    out_wav = out_mid.with_suffix(".wav")
    out_mid.parent.mkdir(parents=True, exist_ok=True)
    tracks, stereo, sr, metrics = build_rule_03(seed=a.seed)
    write_midi(out_mid, tracks, ppq=PPQ, tempo_bpm=84.0)
    _write_wav(out_wav, stereo, sr=sr)
    rep = measure.analyze(out_wav)
    bands = rep["bands_pct"]
    sub_low = bands["sub_<60"] + bands["low_60-250"]
    lowmid = bands["lowmid_250-1k"]
    upper = bands["mid_1k-4k"] + bands["high_4k-10k"]
    low_sm = rep["low140_side_to_mid_db"]
    metrics.update({
        "sub_plus_low_pct": round(sub_low, 3),
        "lowmid_250_1k_pct": round(lowmid, 3),
        "upper_1k_10k_pct": round(upper, 3),
        "low140_side_to_mid_db": low_sm,
        "mono_fold_loss_db": rep["mono_fold_loss_db"],
        "midrange_scoop": (lowmid < sub_low) and (lowmid < upper) and (lowmid < 5.0),
        "pass": (low_sm <= -20.0) and (lowmid < 5.0) and (sub_low > 20.0) and (upper > 10.0),
    })
    print(f"Kural 3 MIDI/WAV: {out_mid} / {out_wav}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

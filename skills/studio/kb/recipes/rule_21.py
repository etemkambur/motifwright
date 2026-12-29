#!/usr/bin/env python3
"""Kural 21 Reçetesi (Faz 2.10): Organik-Sentetik Doku Çarpıştırma (Pizzicato/Marimba + Keskin Analog Filtre).

Amaç:
  Ayrık kayıtlarda organik kısa-sönümlü pizzicato/marimba darbeleri ile keskin rezonanslı sentetik
  pad/synth katmanını çarpıştırır; `Piano Bus` izole tutulur (4 kHz üstü enerji <= %0.05).

Kabul Testi:
  - İzole Piano Bus stem'inde `measure.py --bus piano_bus` -> `hf_above_4k_pct <= 0.05` (PASS)
  - Synth/Hybrid bus'ta keskin üst harmonik kontenjanı (>1 kHz) belirgin biçimde mevcuttur

Kullanım:
  python recipes/rule_21.py --seed 1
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

import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
KB = HERE.parent
OUT_DIR = HERE / "out"
sys.path.insert(0, str(KB / "tools"))

import measure  # noqa: E402
from midiio import write_midi  # noqa: E402

SR = 48000


def write_wav_16(path: Path, x: np.ndarray, sr: int = SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(x)) + 1e-12)
    if peak > 0.891:
        x = x * (0.891 / peak)
    wavfile.write(str(path), sr, (np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16))


def synth_hybrid_and_piano(seed: int, duration_s: float = 8.0, sr: int = SR) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = random.Random(seed)
    n = int(duration_s * sr)
    t = np.arange(n) / sr

    # 1) İzole sıcak keçe piyano bus'ı (C3-G4, 3.6 kHz keçe yumuşatma rafı / LPF -> hf_above_4k <= %0.05)
    piano = np.zeros(n)
    for beat in range(16):
        i0 = int(beat * 0.5 * sr)
        dur = min(int(0.9 * sr), n - i0)
        tt = np.arange(dur) / sr
        f = [261.63, 311.13, 392.00, 311.13][beat % 4]
        env = np.exp(-tt * 3.8) * (1.0 - np.exp(-tt / 0.002))
        piano[i0:i0 + dur] += (0.55 * np.sin(2 * np.pi * f * tt) + 0.20 * np.sin(2 * np.pi * 2 * f * tt)) * env
    sos_felt = signal.butter(4, 2400.0, btype="lowpass", fs=sr, output="sos")
    piano_clean = signal.sosfiltfilt(sos_felt, piano)
    piano_bus = np.stack([piano_clean, piano_clean * 0.96], axis=1)
    piano_bus = piano_bus / (np.max(np.abs(piano_bus)) + 1e-12) * 0.45

    # 2) Organik pizzicato/marimba (orta-üst C5-G5, 2 ms atak + ahşap gövde sönümü)
    org_L, org_R = np.zeros(n), np.zeros(n)
    for step in range(32):
        if step % 2 == 1 and rng.random() < 0.35:
            continue
        i0 = int(step * 0.25 * sr)
        dur = min(int(0.28 * sr), n - i0)
        tt = np.arange(dur) / sr
        f = [523.25, 622.25, 783.99, 698.46][step % 4]
        env = np.exp(-tt * 14.0) * (1.0 - np.exp(-tt / 0.0015))
        tone = (0.65 * np.sin(2 * np.pi * f * tt) + 0.30 * np.sin(2 * np.pi * 4.0 * f * tt) * np.exp(-tt * 40.0)) * env
        org_L[i0:i0 + dur] += tone * 0.85
        org_R[i0:i0 + dur] += tone * 0.55

    # 3) Keskin rezonanslı analog synth (ayrı Synth/Pad bus'ı, 2.2-6 kHz keskin filtreli üst harmonik)
    syn_L, syn_R = np.zeros(n), np.zeros(n)
    for f in [196.0, 293.66]:
        for k in range(1, 24):
            if f * k > 7500:
                break
            amp = 1.0 / (k ** 0.75)
            syn_L += amp * np.sin(2 * np.pi * f * k * t)
            syn_R += amp * np.sin(2 * np.pi * (f * 1.002) * k * t + 0.5)
    # 24 dB/okt keskin analog filtre (1400-7200 Hz, 4.5 kHz civarı rezonans vurgusu)
    sos_syn = signal.butter(4, [1400.0, 7200.0], btype="bandpass", fs=sr, output="sos")
    syn = signal.sosfiltfilt(sos_syn, np.stack([syn_L, syn_R], axis=1), axis=0)
    # Yavaş kabaran nefes
    lfo = 0.45 + 0.55 * (0.5 - 0.5 * np.cos(2 * np.pi * 0.25 * t))
    syn = syn * lfo[:, None]
    syn = syn / (np.max(np.abs(syn)) + 1e-12) * 0.34

    organic_only = piano_bus + np.stack([org_L, org_R], axis=1) * 0.35
    hybrid_full = organic_only + syn
    return piano_bus, organic_only, hybrid_full


def write_demo_midi(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    ppq = 480
    piano_n = [(b * ppq * 2, ppq * 2 - 40, p, 72) for b, p in enumerate([60, 63, 67, 63, 60, 63, 67, 65])]
    pizz_n = [(s * (ppq // 2), 140, [72, 75, 79, 77][s % 4], 78 + rng.randint(-5, 5)) for s in range(32)]
    syn_n = [(0, ppq * 16 - 40, p, 68) for p in [55, 62]]
    write_midi(
        path,
        [{"name": "Piano", "channel": 0, "notes": piano_n},
         {"name": "Violin Pizz", "channel": 1, "notes": pizz_n},
         {"name": "Analog Pad", "channel": 2, "notes": syn_n}],
        ppq=ppq, tempo_bpm=120.0, time_sig=(4, 4),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_21_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    piano_bus, before, after = synth_hybrid_and_piano(args.seed)
    p_piano = OUT_DIR / f"rule_21_seed{args.seed}_piano_bus.wav"
    p_before = OUT_DIR / f"rule_21_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_21_seed{args.seed}_after.wav"
    write_wav_16(p_piano, piano_bus, SR)
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    m_piano = measure.analyze(p_piano, bpm=120.0)
    m_before = measure.analyze(p_before, bpm=120.0)
    m_after = measure.analyze(p_after, bpm=120.0)
    verdicts_piano = measure.check_targets(m_piano, KB / "TARGETS.json", "piano_bus")

    ok_piano = all(r == "PASS" for _, r, _ in verdicts_piano)
    ok_contrast = m_after["hf_above_4k_pct"] > (m_before["hf_above_4k_pct"] + 0.5)
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_piano and ok_contrast and ok_tp)

    report = {
        "rule": 21, "seed": args.seed,
        "piano_bus": m_piano, "piano_bus_verdicts": verdicts_piano,
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_21_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 21 (seed={args.seed}) piano_bus hf>4k={m_piano['hf_above_4k_pct']}% (PASS={ok_piano}) | "
          f"hybrid hf>4k: {m_before['hf_above_4k_pct']}% -> {m_after['hf_above_4k_pct']}% | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

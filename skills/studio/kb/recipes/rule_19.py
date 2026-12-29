#!/usr/bin/env python3
"""Kural 19 Reçetesi (Faz 2.9): Gölge Bas Katmanlama (45-75 Hz Temiz Sinüs + 120-250 Hz Doygun Orta Bas).

Amaç:
  Sub bası saf mono sinüs (45–75 Hz, sıfır detune/chorus) olarak izole eder; 120–250 Hz bandında
  110 Hz HPF'li doygun orta-bas gölgesini crossover ile birleştirir (faz vurması yok).

Kabul Testi:
  - 45–75 Hz bandında tek temiz temel tepe (detune/çift tepe yok)
  - low140_side_to_mid_db <= -20.0 dB ve mono_fold_loss_db >= -1.5 dB

Kullanım:
  python recipes/rule_19.py --seed 1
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


def synthesize_shadow_bass(seed: int, duration_s: float = 8.0, sr: int = SR, clean: bool = True) -> np.ndarray:
    """F0 = 55.0 Hz (A1, 45-75 Hz penceresinin tam ortası)."""
    rng = random.Random(seed)
    t = np.arange(int(duration_s * sr)) / sr
    f0 = 55.0
    env = np.ones_like(t)
    fade = int(0.03 * sr)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)

    if not clean:
        # ÖNCE (hatalı): iki detune'lu + stereo bas katmanı 45-75 Hz'te çakışıyor (faz vurması)
        b1 = 0.30 * np.sin(2 * np.pi * f0 * t)
        b2_L = 0.25 * np.sin(2 * np.pi * (f0 * 1.035) * t + 0.4) + 0.14 * np.sin(2 * np.pi * 2 * f0 * t)
        b2_R = 0.25 * np.sin(2 * np.pi * (f0 * 0.968) * t - 0.8) + 0.14 * np.sin(2 * np.pi * 2 * f0 * t + 0.9)
        x = np.stack([(b1 + b2_L) * env, (b1 + b2_R) * env], axis=1)
    else:
        # SONRA (Kural 19): Saf mono 55 Hz sinüs + 110 Hz HPF'li doygun 120-250 Hz orta-bas gölgesi
        sub_mono = 0.38 * np.sin(2 * np.pi * f0 * t)
        # Orta bas: 2f0 (110 Hz), 3f0 (165 Hz), 4f0 (220 Hz) + yumuşak doygunluk -> 115 Hz HPF + 280 Hz LPF
        raw_mid = (0.30 * np.sin(2 * np.pi * (2 * f0) * t)
                   + 0.24 * np.sin(2 * np.pi * (3 * f0) * t)
                   + 0.14 * np.sin(2 * np.pi * (4 * f0) * t))
        sat_mid = np.tanh(2.2 * raw_mid) / np.tanh(2.2)
        sos_bp = signal.butter(4, [115.0, 280.0], btype="bandpass", fs=sr, output="sos")
        mid_clean = signal.sosfiltfilt(sos_bp, sat_mid) * 0.42
        # Çok hafif stereo hareket sadece >160 Hz'te
        ph = rng.uniform(0.08, 0.14)
        L = (sub_mono + mid_clean) * env
        R = (sub_mono + mid_clean * (1.0 - ph * 0.15)) * env
        x = np.stack([L, R], axis=1)

    return x / (np.max(np.abs(x)) + 1e-12) * 0.65


def check_single_sub_peak(x: np.ndarray, sr: int) -> dict:
    mono = x.mean(axis=1)
    f, pxx = signal.welch(mono, fs=sr, nperseg=65536)
    mask = (f >= 45.0) & (f <= 75.0)
    f_sub, p_sub = f[mask], pxx[mask]
    p_db = 10 * np.log10(p_sub / (np.max(p_sub) + 1e-20) + 1e-20)
    peaks, _ = signal.find_peaks(p_db, height=-12.0, distance=2)
    peak_freqs = [round(float(f_sub[i]), 2) for i in peaks]
    # 120-250 Hz orta bas gücü oranı
    m_mid = (f >= 120.0) & (f <= 250.0)
    mid_to_sub_db = round(float(10 * np.log10((pxx[m_mid].sum() + 1e-20) / (p_sub.sum() + 1e-20))), 2)
    return {"sub_peaks_45_75_hz": peak_freqs, "n_sub_peaks": len(peak_freqs), "mid120_250_to_sub_db": mid_to_sub_db}


def write_demo_midi(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    ppq = 480
    # Sub Bass (A1=33, F1=29, G1=31, A1=33) + Mid Bass 1 oktav üstte
    roots = [33, 29, 31, 33]
    sub = [(i * ppq * 4, ppq * 4 - 40, r, 86) for i, r in enumerate(roots)]
    mid = [(i * ppq * 4, ppq * 4 - 40, r + 12, 78 + rng.randint(-3, 3)) for i, r in enumerate(roots)]
    write_midi(
        path,
        [{"name": "Sub Bass", "channel": 0, "notes": sub},
         {"name": "Mid Bass", "channel": 1, "notes": mid}],
        ppq=ppq, tempo_bpm=92.0, time_sig=(4, 4),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_19_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    before = synthesize_shadow_bass(args.seed, clean=False)
    after = synthesize_shadow_bass(args.seed, clean=True)

    p_before = OUT_DIR / f"rule_19_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_19_seed{args.seed}_after.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    pk_before = check_single_sub_peak(before, SR)
    pk_after = check_single_sub_peak(after, SR)
    m_before = measure.analyze(p_before, bpm=92.0)
    m_after = measure.analyze(p_after, bpm=92.0)

    ok_peak = pk_after["n_sub_peaks"] == 1
    ok_low = m_after["low140_side_to_mid_db"] <= -20.0
    ok_mono = m_after["mono_fold_loss_db"] >= -1.5
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_peak and ok_low and ok_mono and ok_tp)

    report = {
        "rule": 19, "seed": args.seed,
        "sub_check_before": pk_before, "sub_check_after": pk_after,
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_19_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 19 (seed={args.seed}) sub_peaks: {pk_before['sub_peaks_45_75_hz']} -> {pk_after['sub_peaks_45_75_hz']} | "
          f"sub S/M: {m_before['low140_side_to_mid_db']} -> {m_after['low140_side_to_mid_db']} dB | "
          f"mono_fold={m_after['mono_fold_loss_db']} dB | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

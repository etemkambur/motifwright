#!/usr/bin/env python3
"""Kural 17 Reçetesi (Faz 2.7): Dinamik Alan Daraltma ve Genişletme (Mono-to-Stereo Uzay Patlaması).

Amaç:
  YALNIZCA 140 Hz üstünde yan (Side) kanalı daraltıp (dar odak bölümü) 2 ölçü içinde geniş stereo
  alana açar; Kural 38 (140 Hz altı mono kilidi) daima SONRA uygulanır ve 140 Hz altında kazanır.

Kabul Testi:
  - Genişleme sonrası da low140_side_to_mid_db <= -20.0 dB
  - Genişleme bölümünde stereo_correlation belirgin düşer (dar -> geniş), mono_fold_loss_db >= -2.5 dB

Kullanım:
  python recipes/rule_17.py --seed 1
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


def generate_wide_source(seed: int, duration_s: float = 12.0, sr: int = SR) -> np.ndarray:
    rng = random.Random(seed)
    t = np.arange(int(duration_s * sr)) / sr
    # 65 Hz sub (mono) + 330..1046 Hz zengin stereo pad (doğal L/R faz/detune farkı)
    sub = 0.25 * np.sin(2 * np.pi * 65.41 * t)
    ph = rng.uniform(0.6, 1.0)
    hi_L = (0.18 * np.sin(2 * np.pi * 329.63 * t)
            + 0.14 * np.sin(2 * np.pi * 523.25 * t)
            + 0.10 * np.sin(2 * np.pi * 783.99 * t))
    hi_R = (0.18 * np.sin(2 * np.pi * 331.20 * t + ph)
            + 0.14 * np.sin(2 * np.pi * 520.90 * t - 0.8)
            + 0.10 * np.sin(2 * np.pi * 786.50 * t + 1.1))
    env = np.ones_like(t)
    fade = int(0.05 * sr)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)
    x = np.stack([(sub + hi_L) * env, (sub + hi_R) * env], axis=1)
    return x / (np.max(np.abs(x)) + 1e-12) * 0.55


def apply_dynamic_width(x: np.ndarray, sr: int, side_hpf_hz: float = 180.0) -> np.ndarray:
    """0-4 s dar odak (Side x0.15) -> 4-6 s 2 sn genişleme rampası -> 6-12 s geniş uzay (Side x1.25).
    Ardından Kural 38 (180 Hz Side HPF) uygulanır."""
    n = len(x)
    t = np.arange(n) / sr
    mid = 0.5 * (x[:, 0] + x[:, 1])
    side = 0.5 * (x[:, 0] - x[:, 1])

    # Yalnızca 140 Hz üstü Side genişletilir (Kural 38 ön-ayrımı)
    sos_hi = signal.butter(4, side_hpf_hz, btype="highpass", fs=sr, output="sos")
    side_hi = signal.sosfiltfilt(sos_hi, side)

    # Dinamik genişlik eğrisi (S-eğrisi)
    w = np.full(n, 0.12, dtype=np.float64)
    i1, i2 = int(4.0 * sr), int(6.0 * sr)
    ramp = 0.5 - 0.5 * np.cos(np.pi * np.linspace(0.0, 1.0, i2 - i1))
    w[i1:i2] = 0.12 + (1.20 - 0.12) * ramp
    w[i2:] = 1.20

    side_out = side_hi * w
    # Kural 38 her zaman SON: 180 Hz Side HPF tekrar doğrulanır
    side_out = signal.sosfiltfilt(sos_hi, side_out)
    return np.stack([mid + side_out, mid - side_out], axis=1)


def write_demo_midi(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    ppq = 480
    sub = [(bar * ppq * 4, ppq * 4 - 40, p, 84) for bar, p in enumerate([36, 36, 32, 34, 36, 36])]
    pad = []
    for bar, ch in enumerate([[60, 63, 67], [60, 63, 67], [56, 63, 68], [58, 62, 70], [60, 63, 67, 72], [60, 63, 67, 72]]):
        for p in ch:
            pad.append((bar * ppq * 4, ppq * 4 - 60, p, 66 + (12 if bar >= 3 else 0) + rng.randint(-3, 3)))
    write_midi(
        path,
        [{"name": "Sub Bass", "channel": 0, "notes": sub},
         {"name": "Analog Pad", "channel": 1, "notes": pad}],
        ppq=ppq, tempo_bpm=120.0, time_sig=(4, 4),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_17_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    before = generate_wide_source(args.seed)
    after = apply_dynamic_width(before, SR)

    p_before = OUT_DIR / f"rule_17_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_17_seed{args.seed}_after.wav"
    p_narrow = OUT_DIR / f"rule_17_seed{args.seed}_narrow_sec.wav"
    p_wide = OUT_DIR / f"rule_17_seed{args.seed}_wide_sec.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)
    write_wav_16(p_narrow, after[:int(4.0 * SR)], SR)
    write_wav_16(p_wide, after[int(6.0 * SR):], SR)

    m_before = measure.analyze(p_before, bpm=120.0)
    m_after = measure.analyze(p_after, bpm=120.0)
    m_narrow = measure.analyze(p_narrow)
    m_wide = measure.analyze(p_wide)

    corr_drop = round(m_narrow["stereo_correlation"] - m_wide["stereo_correlation"], 3)
    ok_low = (m_after["low140_side_to_mid_db"] <= -20.0) and (m_wide["low140_side_to_mid_db"] <= -20.0)
    ok_corr = corr_drop >= 0.20
    ok_mono = m_wide["mono_fold_loss_db"] >= -2.5
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_low and ok_corr and ok_mono and ok_tp)

    report = {
        "rule": 17, "seed": args.seed,
        "narrow_corr": m_narrow["stereo_correlation"],
        "wide_corr": m_wide["stereo_correlation"],
        "corr_drop": corr_drop,
        "wide_mono_fold_loss_db": m_wide["mono_fold_loss_db"],
        "wide_low140_sm_db": m_wide["low140_side_to_mid_db"],
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_17_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 17 (seed={args.seed}) corr: narrow={m_narrow['stereo_correlation']} -> wide={m_wide['stereo_correlation']} "
          f"(drop={corr_drop}) | wide_sub_SM={m_wide['low140_side_to_mid_db']} dB | "
          f"wide_mono_fold={m_wide['mono_fold_loss_db']} dB | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

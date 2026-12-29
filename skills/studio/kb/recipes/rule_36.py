#!/usr/bin/env python3
"""Kural 36 Reçetesi (Faz 2.14): Armonik Overton Zenginleştirme (2. ve 3. Harmonik / Missing Fundamental).

Amaç:
  Saf 55 Hz (A1) sub-bas sinyaline paralel HPF'li (85 Hz) 2. (110 Hz) ve 3. (165 Hz) + 4. (220 Hz)
  harmonik zenginleştirme uygular; 150 Hz HPF telefon hoparlör benzetiminde basın hâlâ algılanmasını
  kanıtlar. Piyano bus'ı kapsam dışındadır (`hf_above_4k_pct <= 0.05` bozulmaz).

Kabul Testi:
  - Telefon hoparlörü benzetimi (150 Hz 4. derece HPF) sonrası bas RMS enerjisi belirgin biçimde
    yükselir (>-24 dBFS, ÖNCE'ye göre >= +20 dB kazanım)
  - low140_side_to_mid_db <= -20.0 dB ve true_peak_dbtp <= -1.0 dBTP

Kullanım:
  python recipes/rule_36.py --seed 1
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


def generate_pure_sub(seed: int, duration_s: float = 8.0, sr: int = SR) -> np.ndarray:
    _ = random.Random(seed).random()
    t = np.arange(int(duration_s * sr)) / sr
    # 4 ölçülük saf sinüs bas yürüyüşü: A1(55), F1(43.65), G1(49), A1(55)
    freqs = [55.0, 43.65, 49.0, 55.0]
    y = np.zeros_like(t)
    seg_n = len(t) // 4
    for i, f in enumerate(freqs):
        i0, i1 = i * seg_n, (i + 1) * seg_n
        tt = np.arange(i1 - i0) / sr
        env = np.minimum(tt / 0.015, 1.0) * np.minimum(((i1 - i0) / sr - tt) / 0.025, 1.0)
        y[i0:i1] = 0.50 * np.sin(2 * np.pi * f * tt) * np.clip(env, 0.0, 1.0)
    return np.stack([y, y], axis=1)


def enrich_harmonics(sub: np.ndarray, sr: int) -> np.ndarray:
    """Paralel harmonik üretici: 2. harmonik (asimetrik kare) + 3./4. harmonikler (küp/tanh) -> 90-550 Hz bant."""
    x = sub[:, 0]
    # 2. harmonik: x^2 - mean(x^2) (çift harmonik, sıcak oktav)
    h2 = (x * x) - np.mean(x * x)
    # 3. harmonik + yumuşak 4./5. uzantı (150 Hz üstü küçük hoparlör çevirisi için)
    h3 = (x ** 3) * 3.0 + (np.tanh(4.0 * x) - 0.80 * x)
    par = 1.6 * h2 + 1.8 * h3
    sos_bp = signal.butter(4, [90.0, 560.0], btype="bandpass", fs=sr, output="sos")
    par_clean = signal.sosfiltfilt(sos_bp, par)
    out_m = x + par_clean * 1.05
    out = np.stack([out_m, out_m], axis=1)
    pk = float(np.max(np.abs(out)) + 1e-12)
    return out * (0.72 / pk)


def phone_sim_rms_db(x: np.ndarray, sr: int, cutoff_hz: float = 150.0) -> float:
    sos = signal.butter(4, cutoff_hz, btype="highpass", fs=sr, output="sos")
    y = signal.sosfiltfilt(sos, x, axis=0)
    rms = float(np.sqrt(np.mean(y ** 2)) + 1e-12)
    return round(float(20 * np.log10(rms)), 2)


def write_demo_midi(path: Path, seed: int) -> None:
    _ = random.Random(seed).random()
    ppq = 480
    notes = [(i * ppq * 4, ppq * 4 - 40, p, 86) for i, p in enumerate([33, 29, 31, 33])]
    write_midi(path, [{"name": "Sub Bass", "channel": 0, "notes": notes}], ppq=ppq, tempo_bpm=120.0, time_sig=(4, 4))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_36_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    before = generate_pure_sub(args.seed)
    after = enrich_harmonics(before, SR)

    p_before = OUT_DIR / f"rule_36_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_36_seed{args.seed}_after.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    phone_before = phone_sim_rms_db(before, SR, 150.0)
    phone_after = phone_sim_rms_db(after, SR, 150.0)
    phone_gain = round(phone_after - phone_before, 2)

    m_before = measure.analyze(p_before, bpm=120.0)
    m_after = measure.analyze(p_after, bpm=120.0)

    ok_phone = (phone_after >= -24.0) and (phone_gain >= 20.0)
    ok_low = m_after["low140_side_to_mid_db"] <= -20.0
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_phone and ok_low and ok_tp)

    report = {
        "rule": 36, "seed": args.seed,
        "phone_sim_150hz_hpf_rms_db": {"before": phone_before, "after": phone_after, "gain_db": phone_gain},
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_36_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 36 (seed={args.seed}) phone(150Hz HPF) RMS: {phone_before} -> {phone_after} dBFS "
          f"(+{phone_gain} dB) | sub S/M={m_after['low140_side_to_mid_db']} dB | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

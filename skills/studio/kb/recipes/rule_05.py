#!/usr/bin/env python3
"""Kural 5 Reçetesi (Faz 2.5): Rezonanslı Low-Pass Filtre Süpürmeleri + Q Hareketi + Kazanç Telafisi.

Amaç:
  16 ölçü boyunca eksponansiyel LPF kesim süpürmesi (260 Hz -> 5200 Hz) + orta->yüksek->geri çekilen Q
  ve eşzamanlı kazanç telafisi uygular; sub-bas (<100 Hz) filtreden hariç tutulur.

Kabul Testi:
  - Süpürme boyunca bloklar arası True Peak değişimi <= 1.5 dB
  - Kısa-dönem (3 s) LUFS değişimi telafi sayesinde <= 3.0 LU

Kullanım:
  python recipes/rule_05.py --seed 1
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


def biquad_lpf_coeffs(fc: float, q: float, sr: int) -> tuple[np.ndarray, np.ndarray]:
    w0 = 2.0 * np.pi * fc / sr
    cosw, sinw = np.cos(w0), np.sin(w0)
    alpha = sinw / (2.0 * max(q, 0.2))
    b0 = (1.0 - cosw) / 2.0
    b1 = 1.0 - cosw
    b2 = (1.0 - cosw) / 2.0
    a0 = 1.0 + alpha
    a1 = -2.0 * cosw
    a2 = 1.0 - alpha
    return np.array([b0 / a0, b1 / a0, b2 / a0]), np.array([1.0, a1 / a0, a2 / a0])


def generate_saw_pad(seed: int, duration_s: float = 24.0, sr: int = SR) -> np.ndarray:
    """120 Hz üstü harmonikçe zengin stereo analog pad (sub hariç)."""
    rng = random.Random(seed)
    t = np.arange(int(duration_s * sr)) / sr
    freqs = [130.81, 196.00, 233.08, 311.13, 392.00]  # Cm9 açık yerleşim
    L = np.zeros_like(t)
    R = np.zeros_like(t)
    for f in freqs:
        ph = rng.uniform(0, 2 * np.pi)
        # Bant-sınırlı testere (ilk 18 harmonik)
        for k in range(1, 19):
            if f * k > 9000:
                break
            amp = 1.0 / (k ** 1.05)
            L += amp * np.sin(2 * np.pi * f * k * t + ph)
            R += amp * np.sin(2 * np.pi * (f * 1.0015) * k * t + ph + 0.3)
    # 120 Hz HPF: sub içeriği filtreden geçmez
    sos = signal.butter(4, 120.0, btype="highpass", fs=sr, output="sos")
    x = signal.sosfiltfilt(sos, np.stack([L, R], axis=1), axis=0)
    x = x / (np.max(np.abs(x)) + 1e-12) * 0.55
    return x


def sweep_lpf(x: np.ndarray, sr: int, compensate: bool = True, f_start: float = 280.0, f_end: float = 4800.0) -> np.ndarray:
    """Blok tabanlı eksponansiyel rezonanslı LPF süpürmesi + opsiyonel eşzamanlı Q kazanç telafisi."""
    n = len(x)
    blk = 256
    out = np.zeros_like(x)
    zi_L = np.zeros(2)
    zi_R = np.zeros(2)
    # RMS ve TP dengelemesi için blok bazlı işleme
    for i in range(0, n, blk):
        j = min(i + blk, n)
        u = (i + 0.5 * (j - i)) / n
        fc = f_start * ((f_end / f_start) ** u)
        # Q hareketi: orta (1.0) -> yüksek (3.2 @ u=0.78) -> dorukta geri çekme (1.1 @ u=1.0)
        if u < 0.78:
            q = 1.0 + 2.2 * (u / 0.78) ** 1.3
        else:
            q = 3.2 - 2.1 * ((u - 0.78) / 0.22)
        b, a = biquad_lpf_coeffs(fc, q, sr)
        yL, zi_L = signal.lfilter(b, a, x[i:j, 0], zi=zi_L)
        yR, zi_R = signal.lfilter(b, a, x[i:j, 1], zi=zi_R)
        seg = np.stack([yL, yR], axis=1)
        if compensate:
            # Eşzamanlı kazanç telafisi: kesim açıldıkça ve Q arttıkça RMS/TP dengesini koru
            rms = float(np.sqrt(np.mean(seg ** 2)) + 1e-9)
            pk = float(np.max(np.abs(seg)) + 1e-9)
            g_rms = 0.14 / rms
            # Tepe sınırı: True Peak varyasyonunu <= 1.5 dB tut
            g_pk = 0.50 / pk
            gain = min(g_rms, g_pk)
            seg = seg * gain
        out[i:j] = seg
    # Yumuşak baş/son fade
    fade = int(0.05 * sr)
    out[:fade] *= np.linspace(0, 1, fade)[:, None]
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    # Telafi edilmeyen sürümü de -2 dBFS civarında normalize et (kıyas için)
    if not compensate:
        out = out / (np.max(np.abs(out)) + 1e-12) * 0.75
    return out


def measure_sweep_stability(x: np.ndarray, sr: int) -> dict:
    # 3 saniyelik 6 iç dilimde (ilk/son 1.5 s hariç) kısa dönem LUFS ve True Peak yayılımı
    win = int(3.0 * sr)
    tps, lufs_list = [], []
    for start in range(int(1.5 * sr), len(x) - win - int(1.5 * sr), win):
        seg = x[start:start + win]
        tps.append(measure.true_peak_db(seg))
        yk = measure._k_weight(seg, sr)
        pw = float(np.mean(yk ** 2) * 2.0 + 1e-12)
        lufs_list.append(-0.691 + 10.0 * np.log10(pw))
    return {
        "tp_range_db": round(float(max(tps) - min(tps)), 2),
        "short_lufs_range_lu": round(float(max(lufs_list) - min(lufs_list)), 2),
        "tp_per_3s_dbtp": [round(v, 2) for v in tps],
        "short_lufs_per_3s": [round(v, 2) for v in lufs_list],
    }


def write_demo_midi(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    ppq = 480
    notes = []
    # 16 ölçü boyunca tutulan pad akoru (her 4 ölçüde yeniden tetikleme)
    for blk in range(4):
        t0 = blk * ppq * 16
        for p in [60, 63, 67, 70, 74]:
            notes.append((t0, ppq * 16 - 40, p, 74 + rng.randint(-3, 3)))
    write_midi(path, [{"name": "Analog Pad", "channel": 0, "notes": notes}], ppq=ppq, tempo_bpm=120.0, time_sig=(4, 4))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_05_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    raw = generate_saw_pad(args.seed, duration_s=24.0, sr=SR)
    before = sweep_lpf(raw, SR, compensate=False)   # telafisiz
    after = sweep_lpf(raw, SR, compensate=True)     # eşzamanlı Q kazanç telafili

    p_before = OUT_DIR / f"rule_05_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_05_seed{args.seed}_after.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    st_before = measure_sweep_stability(before, SR)
    st_after = measure_sweep_stability(after, SR)
    m_before = measure.analyze(p_before, bpm=120.0)
    m_after = measure.analyze(p_after, bpm=120.0)

    ok_tp_var = st_after["tp_range_db"] <= 1.5
    ok_lufs_var = st_after["short_lufs_range_lu"] <= 3.0
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_tp_var and ok_lufs_var and ok_tp)

    report = {
        "rule": 5, "seed": args.seed,
        "stability_before": st_before, "stability_after": st_after,
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_05_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 5 (seed={args.seed}) TP_range: {st_before['tp_range_db']}->{st_after['tp_range_db']} dB | "
          f"short_LUFS_range: {st_before['short_lufs_range_lu']}->{st_after['short_lufs_range_lu']} LU | "
          f"TP={m_after['true_peak_dbtp']} dBTP | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

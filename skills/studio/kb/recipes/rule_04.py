#!/usr/bin/env python3
"""Kural 4 Reçetesi (Faz 2.4): Bant Kirliliği & Organik Perde Dalgalanması (Wow/Flutter & Mikro Detune).

Amaç:
  100 Hz üstü enstrümanlara 0.4–1.2 Hz wow + 6–14 Hz flutter ve ±7..±9 cent aralığında organik
  perde dalgalanması + yumuşak bant doygunluğu uygular; sub-bas (<100 Hz) kesinlikle hariç tutulur.

Kabul Testi:
  - İzole stem'de perde sapması ±10 cent içinde (librosa.pyin ile ölçüldü)
  - Sub (<100 Hz) katmanda faz vurması / detune yok (low140_side_to_mid_db <= -20 dB)

Kullanım:
  python recipes/rule_04.py --seed 1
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

import librosa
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


def apply_tape_wow_flutter(
    x: np.ndarray,
    sr: int,
    seed: int = 1,
    wow_hz: float = 0.72,
    flutter_hz: float = 8.4,
    max_cents: float = 7.5,
    sat_drive: float = 1.35,
    sub_split_hz: float = 110.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Sub (<110 Hz) dokunulmadan, 110 Hz üstüne modüle gecikme hattı ile wow/flutter + soft tape uygular."""
    rng = random.Random(seed)
    n = len(x)
    t = np.arange(n, dtype=np.float64) / sr
    # Düşük/yüksek bant ayrımı (Kural 4 <-> 19 kapsam kilidi: sub'a detune YASAK)
    sos_lo = signal.butter(4, sub_split_hz, btype="lowpass", fs=sr, output="sos")
    sos_hi = signal.butter(4, sub_split_hz, btype="highpass", fs=sr, output="sos")
    low = signal.sosfiltfilt(sos_lo, x, axis=0)
    high = signal.sosfiltfilt(sos_hi, x, axis=0)

    # Anlık perde sapması (cent): df/f = -d(tau)/dt => tau(t) = -int (df/f) dt
    wow_c = max_cents * 0.78
    flut_c = max_cents * 0.22
    ph_w = rng.uniform(0.0, 2 * np.pi)
    ph_f = rng.uniform(0.0, 2 * np.pi)
    cents_inst = wow_c * np.sin(2 * np.pi * wow_hz * t + ph_w) + flut_c * np.sin(2 * np.pi * flutter_hz * t + ph_f)
    frac_df = (2.0 ** (cents_inst / 1200.0)) - 1.0
    # Gecikme hattı (saniye): 5 ms baz gecikme + entegre faz kayması
    tau_s = 0.005 - np.cumsum(frac_df) / sr
    tau_s = tau_s - np.mean(tau_s) + 0.005
    idx = np.clip(np.arange(n, dtype=np.float64) - tau_s * sr, 0.0, n - 1.001)

    mod_hi = np.zeros_like(high)
    base_idx = np.arange(n, dtype=np.float64)
    for ch in range(high.shape[1]):
        warped = np.interp(idx, base_idx, high[:, ch])
        # Yumuşak bant histerezis benzetimi (asimetrik tanh + üst raf)
        warped = np.tanh(sat_drive * warped + 0.03 * warped * warped) / np.tanh(sat_drive)
        mod_hi[:, ch] = warped

    out = low + mod_hi
    return out, mod_hi


def generate_demo_signal(seed: int, duration_s: float = 8.0, sr: int = SR) -> tuple[np.ndarray, np.ndarray]:
    """Deterministik stereo test sinyali: temiz mono 65.41 Hz sub + 329.63/440 Hz izole üst ton."""
    rng = random.Random(seed)
    t = np.arange(int(duration_s * sr)) / sr
    fade = int(0.05 * sr)
    env = np.ones_like(t)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)

    sub = 0.26 * np.sin(2 * np.pi * 65.41 * t) * env
    # İzole üst stem (E4=329.63 Hz zengin ton; pyin ölçümü için saf net temel)
    ph = rng.uniform(-0.15, 0.15)
    upper_L = (0.28 * np.sin(2 * np.pi * 329.63 * t) + 0.10 * np.sin(2 * np.pi * 659.25 * t)) * env
    upper_R = (0.28 * np.sin(2 * np.pi * 329.63 * t + ph) + 0.10 * np.sin(2 * np.pi * 659.25 * t + ph)) * env
    upper_stem = np.stack([upper_L, upper_R], axis=1)
    full = np.stack([sub + upper_L, sub + upper_R], axis=1)
    scale = 10 ** (-4.0 / 20.0) / (np.max(np.abs(full)) + 1e-12)
    return full * scale, upper_stem * scale


def write_demo_midi(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    ppq = 480
    sub_notes = [(bar * ppq * 4, ppq * 4 - 40, p, 84) for bar, p in enumerate([36, 32, 34, 36])]
    pad_notes = []
    for bar, ch in enumerate([[60, 63, 67], [60, 63, 68], [62, 65, 70], [60, 63, 67]]):
        for p in ch:
            pad_notes.append((bar * ppq * 4, ppq * 4 - 60, p, 70 + rng.randint(-4, 4)))
    write_midi(
        path,
        [{"name": "Sub Bass", "channel": 0, "notes": sub_notes},
         {"name": "Analog Pad", "channel": 1, "notes": pad_notes}],
        ppq=ppq, tempo_bpm=92.0, time_sig=(4, 4),
    )


def measure_pitch_deviation_cents(stem_mono: np.ndarray, sr: int, ref_hz: float = 329.63) -> dict:
    # pyin hızı için 22050 Hz'e indirge
    y22 = librosa.resample(stem_mono.astype(np.float32), orig_sr=sr, target_sr=22050)
    f0, voiced, _ = librosa.pyin(y22, fmin=200.0, fmax=500.0, sr=22050, frame_length=2048, resolution=0.01)
    valid = f0[voiced & np.isfinite(f0)]
    if len(valid) == 0:
        return {"max_abs_cents": None, "p95_abs_cents": None, "std_cents": None}
    cents = 1200.0 * np.log2(valid / ref_hz)
    # İlk/son 100 ms kenar geçişini çıkar
    core = cents[5:-5] if len(cents) > 12 else cents
    return {
        "max_abs_cents": round(float(np.max(np.abs(core))), 2),
        "p95_abs_cents": round(float(np.percentile(np.abs(core), 95)), 2),
        "std_cents": round(float(np.std(core)), 2),
        "mean_cents": round(float(np.mean(core)), 2),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--wow-hz", type=float, default=0.72)
    ap.add_argument("--flutter-hz", type=float, default=8.4)
    ap.add_argument("--max-cents", type=float, default=7.5)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_04_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    full_before, upper_before = generate_demo_signal(args.seed)
    full_after, upper_after = apply_tape_wow_flutter(
        full_before, SR, seed=args.seed, wow_hz=args.wow_hz,
        flutter_hz=args.flutter_hz, max_cents=args.max_cents,
    )

    p_before = OUT_DIR / f"rule_04_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_04_seed{args.seed}_after.wav"
    write_wav_16(p_before, full_before, SR)
    write_wav_16(p_after, full_after, SR)

    m_before = measure.analyze(p_before, bpm=92.0)
    m_after = measure.analyze(p_after, bpm=92.0)
    pyin_before = measure_pitch_deviation_cents(upper_before.mean(axis=1), SR)
    pyin_after = measure_pitch_deviation_cents(upper_after.mean(axis=1), SR)

    ok_cents = (pyin_after["max_abs_cents"] is not None) and (1.5 <= pyin_after["max_abs_cents"] <= 10.0)
    ok_sub = m_after["low140_side_to_mid_db"] <= -20.0
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_cents and ok_sub and ok_tp)

    report = {
        "rule": 4, "seed": args.seed,
        "params": {"wow_hz": args.wow_hz, "flutter_hz": args.flutter_hz, "target_max_cents": args.max_cents},
        "pyin_before": pyin_before, "pyin_after": pyin_after,
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_04_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 4 (seed={args.seed}) pyin max_cents: {pyin_before['max_abs_cents']} -> {pyin_after['max_abs_cents']} "
          f"| sub S/M={m_after['low140_side_to_mid_db']} dB | TP={m_after['true_peak_dbtp']} dBTP | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

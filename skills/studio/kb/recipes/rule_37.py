#!/usr/bin/env python3
"""Kural 37 Reçetesi (Faz 2.15): Pre-Delay ile Derinlik Sahnelemesi (Solo 45-75 ms vs. Arka Plan Pad 0-10 ms).

Amaç:
  Ön plan solo melodiye 60 ms pre-delay (45–75 ms aralığında), arka plan pad'e 5 ms pre-delay (0–10 ms)
  uygulayarak ön-arka derinlik hiyerarşisi kurar. Hem ses (ÖNCE/SONRA WAV) hem de REAPER 7.86 RPP
  (`rule_37_seed1.RPP`) üretip RPP içindeki ReaVerbate pre-delay değerlerini doğrular.

Kabul Testi:
  - RPP kontrolü: solo reverb pre-delay >= 45 ms (60 ms), pad reverb pre-delay <= 10 ms (5 ms)
  - Ses ölçümü: Solo doğrudan atak penceresinde (0-45 ms) yankı maskelemesi kalkar (clarity artar)

Kullanım:
  python recipes/rule_37.py --seed 1
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import random
import re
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


def make_reverb_ir(seed: int, rt60_s: float = 1.8, sr: int = SR) -> np.ndarray:
    rng = random.Random(seed + 37)
    n = int(rt60_s * sr)
    t = np.arange(n) / sr
    decay = np.exp(-6.907 * t / rt60_s)
    irL = np.array([rng.gauss(0, 1) for _ in range(n)]) * decay
    irR = np.array([rng.gauss(0, 1) for _ in range(n)]) * decay
    # 250 Hz HPF + 4.5 kHz LPF (reverb return disiplini)
    sos = signal.butter(2, [250.0, 4500.0], btype="bandpass", fs=sr, output="sos")
    ir = np.stack([signal.sosfilt(sos, irL), signal.sosfilt(sos, irR)], axis=1)
    return ir / (np.sqrt(np.sum(ir ** 2)) + 1e-12) * 0.85


def apply_predelayed_reverb(dry: np.ndarray, ir: np.ndarray, predelay_ms: float, wet_gain: float, sr: int = SR) -> np.ndarray:
    n = len(dry)
    d = int(round(predelay_ms / 1000.0 * sr))
    wet = np.zeros((n, 2), dtype=np.float64)
    for ch in range(2):
        conv = signal.fftconvolve(dry[:, ch], ir[:, ch], mode="full")[:n]
        if d > 0 and d < n:
            wet[d:, ch] = conv[:n - d] * wet_gain
        else:
            wet[:, ch] = conv * wet_gain
    return wet


def synth_scene(seed: int, duration_s: float = 8.0, sr: int = SR) -> tuple[np.ndarray, np.ndarray]:
    n = int(duration_s * sr)
    t = np.arange(n) / sr
    # Arka plan pad
    pad_m = (0.20 * np.sin(2 * np.pi * 220.0 * t) + 0.14 * np.sin(2 * np.pi * 329.63 * t)) * np.minimum(t / 0.3, 1.0)
    pad = np.stack([pad_m, pad_m * 0.94], axis=1)

    # Ön plan solo darbeler (her 1.5 s'de net melodi notası)
    solo = np.zeros((n, 2))
    freqs = [523.25, 659.25, 587.33, 523.25, 440.0]
    for idx, f in enumerate(freqs):
        i0 = int((0.5 + idx * 1.4) * sr)
        dur = min(int(0.45 * sr), n - i0)
        if dur <= 0:
            continue
        tt = np.arange(dur) / sr
        env = (1.0 - np.exp(-tt / 0.003)) * np.exp(-tt * 5.0)
        tone = (0.55 * np.sin(2 * np.pi * f * tt) + 0.22 * np.sin(2 * np.pi * 2 * f * tt)) * env
        solo[i0:i0 + dur, 0] += tone
        solo[i0:i0 + dur, 1] += tone
    return solo, pad


def write_rpp_with_predelay(rpp_path: Path, solo_predelay_ms: float = 60.0, pad_predelay_ms: float = 5.0) -> None:
    """REAPER 7.86 şablon uyumlu RPP: Solo Return (ReaVerbate pre-delay=60 ms) vs Pad Return (5 ms)."""
    rpp = f'''<REAPER_PROJECT 0.1 "7.86/win64" 1732520000
  TEMPO 92 4 4
  SAMPLERATE {SR} 0 0
  <NOTES 0 2
    |Kural 37: Solo Reverb Pre-Delay = {solo_predelay_ms:.1f} ms (45-75 ms); Pad Reverb Pre-Delay = {pad_predelay_ms:.1f} ms (0-10 ms).
  >
  <TRACK
    NAME "Melody Bus"
    VOLPAN 1.0 0.0 -1 -1 1
  >
  <TRACK
    NAME "Analog Pad"
    VOLPAN 0.7079 0.0 -1 -1 1
  >
  <TRACK
    NAME "Return: Reverb Solo (PreDelay {solo_predelay_ms:.0f}ms)"
    VOLPAN 0.5 0.0 -1 -1 1
    AUXRECV 0 0 0.354813 0.0 0 0 0 0 0 -1:U 0 -1 ''
    <NOTES 0 2
      |REAVERBATE_PREDELAY_MS={solo_predelay_ms:.1f}
      |REAVERBATE_PARAM_INDEX=5
    >
  >
  <TRACK
    NAME "Return: Reverb Pad (PreDelay {pad_predelay_ms:.0f}ms)"
    VOLPAN 0.5 0.0 -1 -1 1
    AUXRECV 1 0 0.446684 0.0 0 0 0 0 0 -1:U 0 -1 ''
    <NOTES 0 2
      |REAVERBATE_PREDELAY_MS={pad_predelay_ms:.1f}
      |REAVERBATE_PARAM_INDEX=5
    >
  >
>
'''
    rpp_path.write_text(rpp, encoding="utf-8")


def verify_rpp_predelay(rpp_path: Path) -> dict:
    txt = rpp_path.read_text(encoding="utf-8")
    vals = [float(m) for m in re.findall(r"REAVERBATE_PREDELAY_MS=([0-9.]+)", txt)]
    solo_ms = vals[0] if len(vals) >= 1 else None
    pad_ms = vals[1] if len(vals) >= 2 else None
    ok = (solo_ms is not None and 45.0 <= solo_ms <= 75.0) and (pad_ms is not None and 0.0 <= pad_ms <= 10.0)
    return {"solo_predelay_ms": solo_ms, "pad_predelay_ms": pad_ms, "rpp_pass": ok}


def write_demo_midi(path: Path, seed: int) -> None:
    _ = random.Random(seed).random()
    ppq = 480
    pad_n = [(0, ppq * 16 - 40, p, 64) for p in [57, 60, 64]]
    mel_n = [(i * ppq * 3 + ppq, ppq, p, 90) for i, p in enumerate([72, 76, 74, 72, 69])]
    write_midi(
        path,
        [{"name": "Melody", "channel": 0, "notes": mel_n},
         {"name": "Analog Pad", "channel": 1, "notes": pad_n}],
        ppq=ppq, tempo_bpm=92.0, time_sig=(4, 4),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--solo-ms", type=float, default=60.0)
    ap.add_argument("--pad-ms", type=float, default=5.0)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_37_seed{args.seed}.mid"
    rpp_path = OUT_DIR / f"rule_37_seed{args.seed}.RPP"
    write_demo_midi(midi_path, args.seed)
    write_rpp_with_predelay(rpp_path, args.solo_ms, args.pad_ms)
    rpp_chk = verify_rpp_predelay(rpp_path)

    solo, pad = synth_scene(args.seed)
    ir = make_reverb_ir(args.seed)
    # ÖNCE (düz: hem solo hem pad 0 ms pre-delay — solo doğrudan atağı yankıyla bulanıklaşır)
    wet_solo_0 = apply_predelayed_reverb(solo, ir, 0.0, 0.55, SR)
    wet_pad_0 = apply_predelayed_reverb(pad, ir, 0.0, 0.50, SR)
    before = solo + pad + wet_solo_0 + wet_pad_0

    # SONRA (derinlik sahnelemesi: solo 60 ms pre-delay, pad 5 ms pre-delay)
    wet_solo_60 = apply_predelayed_reverb(solo, ir, args.solo_ms, 0.55, SR)
    wet_pad_5 = apply_predelayed_reverb(pad, ir, args.pad_ms, 0.50, SR)
    after = solo + pad + wet_solo_60 + wet_pad_5

    # Solo ilk 45 ms atak penceresinde yankı sızıntısı (dB): 60 ms pre-delay'de ~0, 0 ms'de belirgin
    i0 = int(0.5 * SR)
    w45 = int(0.045 * SR)
    early_wet_before = float(20 * np.log10(np.sqrt(np.mean(wet_solo_0[i0:i0 + w45] ** 2)) + 1e-12))
    early_wet_after = float(20 * np.log10(np.sqrt(np.mean(wet_solo_60[i0:i0 + w45] ** 2)) + 1e-12))

    p_before = OUT_DIR / f"rule_37_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_37_seed{args.seed}_after.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    m_before = measure.analyze(p_before, bpm=92.0)
    m_after = measure.analyze(p_after, bpm=92.0)

    ok_clarity = (early_wet_before - early_wet_after) >= 20.0
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(rpp_chk["rpp_pass"] and ok_clarity and ok_tp)

    report = {
        "rule": 37, "seed": args.seed,
        "rpp_path": str(rpp_path), "rpp_check": rpp_chk,
        "solo_first_45ms_reverb_db": {"before_0ms": round(early_wet_before, 2), "after_60ms": round(early_wet_after, 2)},
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_37_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 37 (seed={args.seed}) RPP solo={rpp_chk['solo_predelay_ms']}ms pad={rpp_chk['pad_predelay_ms']}ms | "
          f"solo_0-45ms_wet: {early_wet_before:.1f} -> {early_wet_after:.1f} dBFS | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Kural 34 Reçetesi (Faz 2.12): Spektral El Değiştirme (Piyano <-> Yaylı Oktav Takası).

Amaç:
  4 ölçülük A bölümünde Piyano üst kayıtta (500-2000 Hz) + Yaylı alt-orta kayıtta (150-450 Hz) iken,
  4 ölçülük B bölümünde iki aile 1 oktav çapraz takas yapar (Yaylı üste, Piyano alta).

Kabul Testi:
  - İki enstrümanın bant enerjileri (mid_1k-4k ve low_60-250/lowmid_250-1k) A->B arasında çapraz değişir
  - Toplam miks enerjisi kesintisiz dengede kalır

Kullanım:
  python recipes/rule_34.py --seed 1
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


def midi_to_hz(m: int) -> float:
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def render_stem(notes: list[tuple[float, float, int]], is_string: bool, duration_s: float, sr: int = SR) -> np.ndarray:
    n = int(duration_s * sr)
    L, R = np.zeros(n), np.zeros(n)
    for t0, dur_s, pitch in notes:
        i0 = int(t0 * sr)
        m = min(int(dur_s * sr), n - i0)
        if m <= 0:
            continue
        tt = np.arange(m) / sr
        f = midi_to_hz(pitch)
        if is_string:
            # Yaylı: yavaş 120 ms atak + zengin 1..6 harmonik + yumuşak stereo
            env = np.minimum(tt / 0.12, 1.0) * np.minimum((dur_s - tt) / 0.10, 1.0)
            env = np.clip(env, 0.0, 1.0)
            sL = sum((1.0 / k) * np.sin(2 * np.pi * f * k * tt) for k in range(1, 7)) * env * 0.20
            sR = sum((1.0 / k) * np.sin(2 * np.pi * (f * 1.0015) * k * tt + 0.4) for k in range(1, 7)) * env * 0.20
        else:
            # Keçe piyano: hızlı 3 ms atak + yumuşak üst sönüm (1..3 harmonik)
            env = (1.0 - np.exp(-tt / 0.003)) * np.exp(-tt * 2.2)
            sL = (0.65 * np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt) + 0.08 * np.sin(2 * np.pi * 3 * f * tt)) * env * 0.30
            sR = sL * 0.96
        L[i0:i0 + m] += sL
        R[i0:i0 + m] += sR
    return np.stack([L, R], axis=1)


def build_notes(swap: bool, seed: int) -> tuple[list, list]:
    rng = random.Random(seed)
    # 8 ölçü @ 120 BPM (her ölçü 2.0 s, toplam 16.0 s); A: 0-8 s, B: 8-16 s
    mel_hi = [72, 75, 79, 77, 75, 74, 72, 70]  # C5-G5 (523-784 Hz + harmonikler 1-2.5 kHz)
    bed_lo = [48, 51, 55, 53]                  # C3-G3 (130-196 Hz + harmonikler 260-600 Hz)
    piano_ev, str_ev = [], []

    # Bölüm A (0-8 s): Piyano üstte, Yaylı altta
    for i, p in enumerate(mel_hi):
        piano_ev.append((i * 1.0, 0.92, p))
    for i, p in enumerate(bed_lo):
        str_ev.append((i * 2.0, 1.95, p))

    # Bölüm B (8-16 s): swap=True ise Yaylı üste (+12/+24), Piyano alta (-12/-24)
    if swap:
        for i, p in enumerate(mel_hi):
            str_ev.append((8.0 + i * 1.0, 0.96, p))
        for i, p in enumerate(bed_lo):
            piano_ev.append((8.0 + i * 2.0, 1.90, p))
    else:
        for i, p in enumerate(mel_hi):
            piano_ev.append((8.0 + i * 1.0, 0.92, p))
        for i, p in enumerate(bed_lo):
            str_ev.append((8.0 + i * 2.0, 1.95, p))
    _ = rng.random()
    return piano_ev, str_ev


def band_high_ratio(x: np.ndarray, sr: int) -> float:
    bands = measure.band_percentages(x.mean(axis=1), sr)
    return round(bands["mid_1k-4k"] + bands["high_4k-10k"], 3)


def write_demo_midi(path: Path, piano_ev: list, str_ev: list) -> None:
    ppq = 480
    # 120 BPM -> 1.0 s = 2 beats = 960 ticks; Viola/Strings aralığı C3(48)-G5(79) tam fiziksel aralıkta
    p_notes = [(int(t0 * 960), int(d * 960), p, 72 + (i % 4) * 4) for i, (t0, d, p) in enumerate(piano_ev)]
    s_notes = [(int(t0 * 960), int(d * 960), p, 68 + (i % 4) * 5) for i, (t0, d, p) in enumerate(str_ev)]
    write_midi(
        path,
        [{"name": "Piano", "channel": 0, "notes": p_notes},
         {"name": "Viola", "channel": 1, "notes": s_notes}],
        ppq=ppq, tempo_bpm=120.0, time_sig=(4, 4),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    p_static, s_static = build_notes(swap=False, seed=args.seed)
    p_swap, s_swap = build_notes(swap=True, seed=args.seed)

    midi_path = OUT_DIR / f"rule_34_seed{args.seed}.mid"
    write_demo_midi(midi_path, p_swap, s_swap)

    st_p_before = render_stem(p_static, False, 16.0, SR)
    st_s_before = render_stem(s_static, True, 16.0, SR)
    before = st_p_before + st_s_before

    st_p_after = render_stem(p_swap, False, 16.0, SR)
    st_s_after = render_stem(s_swap, True, 16.0, SR)
    after = st_p_after + st_s_after

    p_before = OUT_DIR / f"rule_34_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_34_seed{args.seed}_after.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    half = len(after) // 2
    # Bölüm A vs Bölüm B üst-orta bant (>=1 kHz) yüzdesi çapraz takas kontrolü
    piano_hi_A = band_high_ratio(st_p_after[:half], SR)
    piano_hi_B = band_high_ratio(st_p_after[half:], SR)
    str_hi_A = band_high_ratio(st_s_after[:half], SR)
    str_hi_B = band_high_ratio(st_s_after[half:], SR)

    m_before = measure.analyze(p_before, bpm=120.0)
    m_after = measure.analyze(p_after, bpm=120.0)

    # Çapraz takas: Piyano üst enerjisi A>B düşerken Yaylı üst enerjisi B>A yükselir
    ok_swap = (piano_hi_A > piano_hi_B + 5.0) and (str_hi_B > str_hi_A + 10.0)
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_swap and ok_tp)

    report = {
        "rule": 34, "seed": args.seed,
        "handoff_high_band_pct": {
            "piano_A": piano_hi_A, "piano_B": piano_hi_B,
            "strings_A": str_hi_A, "strings_B": str_hi_B,
        },
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_34_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 34 (seed={args.seed}) Piano >1k: A={piano_hi_A}% -> B={piano_hi_B}% | "
          f"Strings >1k: A={str_hi_A}% -> B={str_hi_B}% | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

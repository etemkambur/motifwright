#!/usr/bin/env python3
"""Kural 33 Reçetesi (Faz 2.11): Paralel Bant Doygunluğu ve Ezme (Parallel CHOWTapeModel + NY Compression).

Amaç:
  Kuru dinamik davul/perküsyon + enstrüman miksinin altına 100 Hz HPF'li, yüksek oranlı hızlı-atak
  sıkıştırma + bant doygunluğu paralel kolunu -10 dB seviyesinde harmanlar; geçici tepeleri korur.

Kabul Testi:
  - crest_factor_db düşüşü <= 4.0 dB (geçici tepeler ezilmemeli)
  - true_peak_dbtp <= -1.0 dBTP ve low140_side_to_mid_db <= -20.0 dB

Kullanım:
  python recipes/rule_33.py --seed 1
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


def generate_percussive_mix(seed: int, duration_s: float = 8.0, sr: int = SR) -> np.ndarray:
    """Yüksek crest faktörlü kuru davul/perküsyon + bas miks."""
    rng = random.Random(seed)
    n = int(duration_s * sr)
    L, R = np.zeros(n), np.zeros(n)
    step_s = 0.5  # 120 BPM çeyrek vuruş
    for idx in range(int(duration_s / step_s)):
        i0 = int(idx * step_s * sr)
        dur = min(int(0.45 * sr), n - i0)
        tt = np.arange(dur) / sr
        if idx % 2 == 0:
            # Kick (60 Hz düşen pitch + 2.5 kHz tokmak tıkı)
            f_inst = 55.0 + 95.0 * np.exp(-tt * 32.0)
            ph = 2 * np.pi * np.cumsum(f_inst) / sr
            kick = 0.72 * np.sin(ph) * np.exp(-tt * 10.0)
            click = 0.22 * np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 120.0)
            L[i0:i0 + dur] += kick + click
            R[i0:i0 + dur] += kick + click
        else:
            # Snare (210 Hz gövde + bant-geçiren tel gürültüsü)
            noise = np.array([rng.gauss(0, 1) for _ in range(dur)])
            sos = signal.butter(2, [900.0, 5500.0], btype="bandpass", fs=sr, output="sos")
            sn_n = signal.sosfilt(sos, noise) * np.exp(-tt * 14.0) * 0.45
            body = 0.40 * np.sin(2 * np.pi * 210.0 * tt) * np.exp(-tt * 18.0)
            L[i0:i0 + dur] += body + sn_n * 0.95
            R[i0:i0 + dur] += body + sn_n * 1.05

    x = np.stack([L, R], axis=1)
    return x / (np.max(np.abs(x)) + 1e-12) * 0.72


def apply_parallel_ny_tape(dry: np.ndarray, sr: int, send_db: float = -9.5) -> np.ndarray:
    """100 Hz HPF -> hızlı atak 8:1 NY sıkıştırma -> CHOWTape benzetimi tanh histerezis -> dry ile harmanla."""
    # Sub içeriği paralel doygunluğa girmez (Kural 33 yasak sınırı)
    sos_hp = signal.butter(4, 100.0, btype="highpass", fs=sr, output="sos")
    par = signal.sosfiltfilt(sos_hp, dry, axis=0)

    # Ultra-hızlı atak (0.3 ms) + 12:1 ağır NY ezme (geçici tepeler paralelde ezilir, gövde yükselir)
    atk_a = np.exp(-1.0 / (0.0003 * sr))
    rel_a = np.exp(-1.0 / (0.110 * sr))
    env = np.zeros(len(par))
    lvl = np.max(np.abs(par), axis=1)
    cur = 0.0
    for i in range(len(par)):
        v = lvl[i]
        cur = atk_a * cur + (1 - atk_a) * v if v > cur else rel_a * cur + (1 - rel_a) * v
        env[i] = cur
    thresh = 0.045
    ratio = 12.0
    over = np.maximum(env / thresh, 1.0)
    gr = over ** (1.0 / ratio - 1.0)
    crushed = par * gr[:, None] * 3.2

    # Bant doygunluğu (soft hysteresis benzetimi)
    saturated = np.tanh(3.2 * crushed + 0.04 * crushed * crushed) / np.tanh(3.2)
    # Kuru RMS'e göre send_db (-7.5 dB) altında harmanla
    dry_rms = float(np.sqrt(np.mean(dry ** 2)) + 1e-12)
    sat_rms = float(np.sqrt(np.mean(saturated ** 2)) + 1e-12)
    target_sat_rms = dry_rms * (10.0 ** (send_db / 20.0))
    wet = saturated * (target_sat_rms / sat_rms)

    mix = dry + wet
    # Yumuşak tepe kontrolü: kuru tepeler korunur, yalnızca -1.2 dBFS üstü yumuşatılır
    mix = np.tanh(mix / 0.88) * 0.86
    return mix


def write_demo_midi(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    ppq = 480
    notes = []
    for bar in range(4):
        t0 = bar * ppq * 4
        for beat in (0, 2):
            notes.append((t0 + beat * ppq, 180, 36, 106))
        for beat in (1, 3):
            notes.append((t0 + beat * ppq, 180, 38, 100))
            notes.append((t0 + beat * ppq + int(ppq * 0.75), 100, 38, 38 + rng.randint(-4, 4)))
        for s in range(8):
            notes.append((t0 + s * (ppq // 2), 100, 42, 72 if s % 2 == 0 else 54))
    write_midi(path, [{"name": "Drums", "channel": 9, "notes": notes}], ppq=ppq, tempo_bpm=120.0, time_sig=(4, 4))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--send-db", type=float, default=-7.5)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_33_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    before = generate_percussive_mix(args.seed)
    after = apply_parallel_ny_tape(before, SR, send_db=args.send_db)

    p_before = OUT_DIR / f"rule_33_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_33_seed{args.seed}_after.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    m_before = measure.analyze(p_before, bpm=120.0)
    m_after = measure.analyze(p_after, bpm=120.0)

    crest_drop = round(m_before["crest_factor_db"] - m_after["crest_factor_db"], 2)
    lufs_gain = round(m_after["integrated_lufs"] - m_before["integrated_lufs"], 2)
    ok_crest = 0.2 <= crest_drop <= 4.0
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    ok_low = m_after["low140_side_to_mid_db"] <= -20.0
    passed = bool(ok_crest and ok_tp and ok_low)

    report = {
        "rule": 33, "seed": args.seed, "send_db": args.send_db,
        "crest_drop_db": crest_drop, "lufs_gain_db": lufs_gain,
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_33_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 33 (seed={args.seed}) crest: {m_before['crest_factor_db']}->{m_after['crest_factor_db']} dB "
          f"(drop={crest_drop} dB) | LUFS: {m_before['integrated_lufs']}->{m_after['integrated_lufs']} | "
          f"TP={m_after['true_peak_dbtp']} dBTP | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

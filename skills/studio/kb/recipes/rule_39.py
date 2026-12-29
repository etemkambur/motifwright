#!/usr/bin/env python3
"""Kural 39 Reçetesi (Faz 2.16): Dinamik Reverb Ducking (Nota Çalarken Yankıyı Kısma, Cümle Sonunda Açma).

Amaç:
  Kuru solo melodi sinyali yan zincir (sidechain) anahtarı olarak reverb return izindeki kompresörü
  sürer: nota aktifken reverb -6 dB bastırılır, cümle arasındaki boşlukta 200 ms salım ile açılır.
  Kural 37 ile birlikte kullanıldığında pre-delay sabit tutulur (50 ms).

Kabul Testi:
  - Reverb return kazanç/enerjisi kuru nota yoğunluğuyla ters ilişkili (Pearson r < -0.50)
  - Aktif nota anında reverb bastırması -3..-8 dB aralığında

Kullanım:
  python recipes/rule_39.py --seed 1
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


def synth_melody_with_gaps(seed: int, duration_s: float = 10.0, sr: int = SR) -> np.ndarray:
    _ = random.Random(seed).random()
    n = int(duration_s * sr)
    mono = np.zeros(n)
    # 2 cümle (0.4-2.8 s ve 5.2-7.6 s), aralarında uzun nefes/yankı boşlukları (2.8-5.2 s ve 7.6-10.0 s)
    events = [
        (0.4, 0.55, 523.25), (1.0, 0.55, 587.33), (1.6, 0.55, 659.25), (2.2, 0.60, 587.33),
        (5.2, 0.55, 659.25), (5.8, 0.55, 783.99), (6.4, 0.55, 659.25), (7.0, 0.60, 523.25),
    ]
    for t0, dur_s, f in events:
        i0 = int(t0 * sr)
        m = min(int(dur_s * sr), n - i0)
        tt = np.arange(m) / sr
        env = (1.0 - np.exp(-tt / 0.008)) * np.minimum((dur_s - tt) / 0.06, 1.0)
        tone = (0.55 * np.sin(2 * np.pi * f * tt) + 0.18 * np.sin(2 * np.pi * 2 * f * tt)) * np.clip(env, 0, 1)
        mono[i0:i0 + m] += tone
    return np.stack([mono, mono], axis=1)


def make_long_reverb(dry: np.ndarray, seed: int, predelay_ms: float = 50.0, rt60_s: float = 2.6, sr: int = SR) -> np.ndarray:
    rng = random.Random(seed + 39)
    n_ir = int(rt60_s * sr)
    t = np.arange(n_ir) / sr
    dec = np.exp(-6.907 * t / rt60_s)
    irL = np.array([rng.gauss(0, 1) for _ in range(n_ir)]) * dec
    irR = np.array([rng.gauss(0, 1) for _ in range(n_ir)]) * dec
    sos = signal.butter(2, [250.0, 4800.0], btype="bandpass", fs=sr, output="sos")
    ir = np.stack([signal.sosfilt(sos, irL), signal.sosfilt(sos, irR)], axis=1)
    ir = ir / (np.sqrt(np.mean(ir ** 2)) + 1e-12) * 0.045
    d = int(round(predelay_ms / 1000.0 * sr))
    wet = np.zeros_like(dry)
    for ch in range(2):
        conv = signal.fftconvolve(dry[:, ch], ir[:, ch], mode="full")[:len(dry)]
        wet[d:, ch] = conv[:len(dry) - d] * 0.65
    return wet


def sidechain_duck(wet: np.ndarray, key: np.ndarray, sr: int, max_duck_db: float = -6.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Hızlı atak (12 ms), cümleye uyumlu salım (220 ms) yan zincir ducking."""
    key_abs = np.max(np.abs(key), axis=1)
    atk_a = np.exp(-1.0 / (0.012 * sr))
    rel_a = np.exp(-1.0 / (0.220 * sr))
    env = np.zeros(len(key_abs))
    cur = 0.0
    for i in range(len(key_abs)):
        v = key_abs[i]
        cur = atk_a * cur + (1 - atk_a) * v if v > cur else rel_a * cur + (1 - rel_a) * v
        env[i] = cur
    # 0..1 normalize aktivite -> 0 .. max_duck_db kazanç düşüşü
    act = np.clip((env - 0.03) / 0.25, 0.0, 1.0)
    gr_db = act * max_duck_db
    gain = 10.0 ** (gr_db / 20.0)
    return wet * gain[:, None], env, gr_db


def write_demo_midi(path: Path, seed: int) -> None:
    _ = random.Random(seed).random()
    ppq = 480
    # 120 BPM: 2 ölçü cümle + 2 ölçü yankı boşluğu + 2 ölçü cümle + 2 ölçü boşluk
    notes = [
        (0, 420, 72, 86), (ppq, 420, 74, 84), (ppq * 2, 420, 76, 90), (ppq * 3, 520, 74, 82),
        (ppq * 8, 420, 76, 88), (ppq * 9, 420, 79, 92), (ppq * 10, 420, 76, 84), (ppq * 11, 520, 72, 80),
    ]
    write_midi(path, [{"name": "Melody", "channel": 0, "notes": notes}], ppq=ppq, tempo_bpm=120.0, time_sig=(4, 4))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--duck-db", type=float, default=-6.0)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_39_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    dry = synth_melody_with_gaps(args.seed)
    wet_raw = make_long_reverb(dry, args.seed, predelay_ms=50.0)
    wet_ducked, key_env, gr_db = sidechain_duck(wet_raw, dry, SR, max_duck_db=args.duck_db)

    before = dry + wet_raw
    after = dry + wet_ducked

    p_before = OUT_DIR / f"rule_39_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_39_seed{args.seed}_after.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    # 50 ms bloklarda kuru aktivite vs reverb kazanç düşüşü ters korelasyonu
    hop = int(0.05 * SR)
    k_blk = np.array([np.mean(key_env[i:i + hop]) for i in range(0, len(key_env) - hop, hop)])
    g_blk = np.array([np.mean(gr_db[i:i + hop]) for i in range(0, len(gr_db) - hop, hop)])
    corr_inv = round(float(np.corrcoef(k_blk, g_blk)[0, 1]), 3)
    min_gr_db = round(float(np.min(gr_db)), 2)
    # Cümle anı (1.0-2.5 s) vs boşluk anı (3.0-4.5 s) reverb seviye kıyaslaması
    rev_active_db = round(float(20 * np.log10(np.sqrt(np.mean(wet_ducked[int(1.0 * SR):int(2.5 * SR)] ** 2)) + 1e-12)), 2)
    rev_raw_active_db = round(float(20 * np.log10(np.sqrt(np.mean(wet_raw[int(1.0 * SR):int(2.5 * SR)] ** 2)) + 1e-12)), 2)
    active_duck_measured = round(rev_active_db - rev_raw_active_db, 2)

    m_before = measure.analyze(p_before, bpm=120.0)
    m_after = measure.analyze(p_after, bpm=120.0)

    ok_inv = corr_inv <= -0.70
    ok_range = -8.0 <= active_duck_measured <= -3.0
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_inv and ok_range and ok_tp)

    report = {
        "rule": 39, "seed": args.seed,
        "ducking_metrics": {
            "key_vs_reverb_gain_corr": corr_inv,
            "active_phrase_duck_db": active_duck_measured,
            "peak_gr_db": min_gr_db,
            "fixed_predelay_ms": 50.0,
        },
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_39_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 39 (seed={args.seed}) key_vs_rev_corr={corr_inv} | active_duck={active_duck_measured} dB "
          f"(peak_gr={min_gr_db} dB) | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

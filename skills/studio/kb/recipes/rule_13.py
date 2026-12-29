#!/usr/bin/env python3
"""Kural 13 Reçetesi (Faz 2.6): Mikro-Doku ve Hayalet Katmanlar (-24 dB Stereo Ear Candy).

Amaç:
  Ana miksin ~-24 dB altında (<= -22 dB), 140 Hz üstünde (tercihen >500 Hz) geniş stereo mikro-doku
  (yumuşak hava + kristal armonik kıvılcımlar) ekler; mono toplama kaybını -1.5 dB içinde korur.

Kabul Testi:
  - Katman stem'i ana mikse göre <= -22.0 dB
  - mono_fold_loss_db >= -1.5 dB ve low140_side_to_mid_db <= -20.0 dB

Kullanım:
  python recipes/rule_13.py --seed 1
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


def generate_main_mix(seed: int, duration_s: float = 10.0, sr: int = SR) -> np.ndarray:
    rng = random.Random(seed)
    t = np.arange(int(duration_s * sr)) / sr
    # Temiz mono-ağır temel + sıcak orta akor
    bass = 0.30 * np.sin(2 * np.pi * 65.41 * t) + 0.14 * np.sin(2 * np.pi * 130.81 * t)
    mid_L = 0.16 * np.sin(2 * np.pi * 261.63 * t) + 0.11 * np.sin(2 * np.pi * 392.0 * t + 0.2)
    mid_R = 0.16 * np.sin(2 * np.pi * 261.63 * t + 0.15) + 0.11 * np.sin(2 * np.pi * 392.0 * t - 0.1)
    env = np.ones_like(t)
    fade = int(0.05 * sr)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)
    x = np.stack([(bass + mid_L) * env, (bass + mid_R) * env], axis=1)
    return x / (np.max(np.abs(x)) + 1e-12) * 0.55


def generate_ear_candy_layer(seed: int, main_rms: float, target_rel_db: float = -24.0, duration_s: float = 10.0, sr: int = SR) -> np.ndarray:
    rng = random.Random(seed + 13)
    n = int(duration_s * sr)
    t = np.arange(n) / sr
    # 140 Hz üstü (>600 Hz) bağımsız L/R gürültü + seyrek kristal armonik parıltılar
    nL = np.array([rng.gauss(0.0, 1.0) for _ in range(n)])
    nR = np.array([rng.gauss(0.0, 1.0) for _ in range(n)])
    sos_bp = signal.butter(4, [800.0, 6500.0], btype="bandpass", fs=sr, output="sos")
    tex_L = signal.sosfiltfilt(sos_bp, nL) * 0.25
    tex_R = signal.sosfiltfilt(sos_bp, nR) * 0.25

    # Yalnızca 2.5 s ve 6.5 s'de seyrek stereo "ear candy" kıvılcım (her ölçüye serpilmez)
    for onset_s, freq, pan in [(2.5, 1567.98, 0.25), (6.5, 2093.00, 0.75)]:
        i0 = int(onset_s * sr)
        dur = int(1.6 * sr)
        if i0 + dur < n:
            tt = np.arange(dur) / sr
            env = np.sin(np.pi * tt / 1.6) ** 2
            bell = np.sin(2 * np.pi * freq * tt) * env
            tex_L[i0:i0 + dur] += bell * np.cos(pan * np.pi / 2)
            tex_R[i0:i0 + dur] += bell * np.sin(pan * np.pi / 2)

    layer = np.stack([tex_L, tex_R], axis=1)
    # 200 Hz HPF garantisi (asla 140 Hz altına sızmaz)
    sos_hp = signal.butter(4, 200.0, btype="highpass", fs=sr, output="sos")
    layer = signal.sosfiltfilt(sos_hp, layer, axis=0)
    cur_rms = float(np.sqrt(np.mean(layer ** 2)) + 1e-12)
    target_rms = main_rms * (10.0 ** (target_rel_db / 20.0))
    return layer * (target_rms / cur_rms)


def write_demo_midi(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    ppq = 480
    main_notes = [(bar * ppq * 4, ppq * 4 - 40, p, 80) for bar, p in enumerate([48, 48, 44, 48])]
    # Seyrek hayalet katman: 4 ölçüde yalnızca 2 yüksek kristal vuruş (vel 24-30)
    ghost_notes = [(ppq * 5, ppq * 2, 91, 26 + rng.randint(-2, 2)), (ppq * 13, ppq * 2, 96, 24 + rng.randint(-2, 2))]
    write_midi(
        path,
        [{"name": "Analog Pad", "channel": 0, "notes": main_notes},
         {"name": "FX EarCandy", "channel": 1, "notes": ghost_notes}],
        ppq=ppq, tempo_bpm=96.0, time_sig=(4, 4),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--rel-db", type=float, default=-24.0)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_13_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    main_mix = generate_main_mix(args.seed)
    main_rms = float(np.sqrt(np.mean(main_mix ** 2)) + 1e-12)
    layer = generate_ear_candy_layer(args.seed, main_rms, target_rel_db=args.rel_db)
    after = main_mix + layer

    p_before = OUT_DIR / f"rule_13_seed{args.seed}_before.wav"
    p_layer = OUT_DIR / f"rule_13_seed{args.seed}_layer.wav"
    p_after = OUT_DIR / f"rule_13_seed{args.seed}_after.wav"
    write_wav_16(p_before, main_mix, SR)
    write_wav_16(p_layer, layer, SR)
    write_wav_16(p_after, after, SR)

    m_before = measure.analyze(p_before, bpm=96.0)
    m_layer = measure.analyze(p_layer, bpm=96.0)
    m_after = measure.analyze(p_after, bpm=96.0)

    rel_db_measured = round(float(20 * np.log10((np.sqrt(np.mean(layer ** 2)) + 1e-12) / main_rms)), 2)
    ok_rel = rel_db_measured <= -22.0
    ok_mono = m_after["mono_fold_loss_db"] >= -1.5
    ok_low = m_after["low140_side_to_mid_db"] <= -20.0
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_rel and ok_mono and ok_low and ok_tp)

    report = {
        "rule": 13, "seed": args.seed,
        "layer_rel_to_main_db": rel_db_measured,
        "layer_stereo_corr": m_layer["stereo_correlation"],
        "before": m_before, "layer": m_layer, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_13_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 13 (seed={args.seed}) layer_rel={rel_db_measured} dB | layer_corr={m_layer['stereo_correlation']} | "
          f"mono_fold={m_after['mono_fold_loss_db']} dB | sub S/M={m_after['low140_side_to_mid_db']} dB | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

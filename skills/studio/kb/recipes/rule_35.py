#!/usr/bin/env python3
"""Kural 35 Reçetesi (Faz 2.13): Geçici Atak Şekillendirme Kontrastı (150-400 ms Pad vs. 0-5 ms Pluck).

Amaç:
  Aynı tonal alanda iki tamamen ayrık zarf atak kümesi kurar:
    - Kabaran Pad kümesi: 150–400 ms yükselen zarf (ritmik gecikmeyi önlemek için 180 ms önceden tetiklenir)
    - Keskin Atak kümesi: 0–5 ms geçici tepe (pizzicato / marimba / keskin pluck)

Kabul Testi:
  - Ölçülen 10%->90% zarf atak süreleri iki net ayrı kümede: pad in [150, 400] ms, pluck in [0, 5] ms
  - true_peak_dbtp <= -1.0 dBTP

Kullanım:
  python recipes/rule_35.py --seed 1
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


def measure_attack_10_90_ms(mono_note: np.ndarray, sr: int) -> float:
    """Hilbert zarfı üzerinden 10% -> 90% yükselme süresini (ms) ölçer."""
    from scipy.signal import hilbert
    env = np.abs(hilbert(mono_note))
    # 1 ms hareketli ortalama ile taşıyıcı dalgalanmasını düzelt
    win = max(1, int(0.001 * sr))
    env = np.convolve(env, np.ones(win) / win, mode="same")
    pk_idx = int(np.argmax(env))
    pk = float(env[pk_idx] + 1e-12)
    head = env[:pk_idx + 1]
    i10 = int(np.argmax(head >= 0.10 * pk))
    i90 = int(np.argmax(head >= 0.90 * pk))
    return round(float(max(0, i90 - i10) / sr * 1000.0), 2)


def synth_layer(attack_ms: float, freqs: list[float], onsets_s: list[float], note_dur_s: float, duration_s: float, sr: int = SR) -> tuple[np.ndarray, list[float]]:
    n = int(duration_s * sr)
    L, R = np.zeros(n), np.zeros(n)
    measured = []
    atk_s = attack_ms / 1000.0
    for idx, t0 in enumerate(onsets_s):
        i0 = int(t0 * sr)
        m = min(int(note_dur_s * sr), n - i0)
        if m <= 0:
            continue
        tt = np.arange(m) / sr
        f = freqs[idx % len(freqs)]
        if atk_s <= 0.01:
            # Keskin 0-5 ms atak + kısa vurmalı sönüm
            env = np.minimum(tt / max(atk_s, 1e-4), 1.0) * np.exp(-np.maximum(tt - atk_s, 0.0) * 9.0)
        else:
            # Yavaş 150-400 ms raised-cosine kabarma + yumuşak sustain/release
            rise = np.where(tt < atk_s, 0.5 - 0.5 * np.cos(np.pi * tt / atk_s), 1.0)
            rel = np.clip((note_dur_s - tt) / 0.25, 0.0, 1.0)
            env = rise * rel
        wave = (0.65 * np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)) * env
        measured.append(measure_attack_10_90_ms(wave, sr))
        L[i0:i0 + m] += wave * 0.35
        R[i0:i0 + m] += wave * (0.32 if atk_s > 0.01 else 0.36)
    return np.stack([L, R], axis=1), measured


def write_demo_midi(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    ppq = 480
    # 120 BPM (1 beat = 500 ms). Pad 180 ms (~173 tick) erken tetiklenir; Marimba tam vuruşta.
    pad_n = [(max(0, bar * ppq * 4 - (170 if bar > 0 else 0)), ppq * 4 - 40, p, 70)
             for bar, ch in enumerate([[48, 55, 63], [44, 51, 60], [46, 53, 62], [48, 55, 63]])
             for p in ch]
    pluck_n = [(s * ppq, 180, [72, 75, 79, 77][s % 4], 88 + rng.randint(-4, 4)) for s in range(16)]
    write_midi(
        path,
        [{"name": "Analog Pad", "channel": 0, "notes": pad_n},
         {"name": "Marimba", "channel": 1, "notes": pluck_n}],
        ppq=ppq, tempo_bpm=120.0, time_sig=(4, 4),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_35_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    # ÖNCE (çamurlu: her iki katman da yavaş 260 ms atakla karışıyor)
    pad_slow, atk_pad = synth_layer(300.0, [261.63, 207.65, 233.08, 261.63], [0.05, 2.0, 4.0, 6.0], 1.85, 8.0, SR)
    mel_muddy, atk_muddy = synth_layer(240.0, [523.25, 622.25, 783.99, 698.46], [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.2], 0.75, 8.0, SR)
    before = pad_slow + mel_muddy * 0.85

    # SONRA (kontrast: kabaran 300 ms pad + keskin 2.5 ms marimba/pluck)
    mel_sharp, atk_sharp = synth_layer(2.5, [523.25, 622.25, 783.99, 698.46], [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.2], 0.45, 8.0, SR)
    after = pad_slow + mel_sharp * 0.95

    p_before = OUT_DIR / f"rule_35_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_35_seed{args.seed}_after.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    m_before = measure.analyze(p_before, bpm=120.0)
    m_after = measure.analyze(p_after, bpm=120.0)

    med_pad = round(float(np.median(atk_pad)), 2)
    med_sharp = round(float(np.median(atk_sharp)), 2)
    med_muddy = round(float(np.median(atk_muddy)), 2)
    ok_clusters = (150.0 <= med_pad <= 400.0) and (0.0 <= med_sharp <= 5.0)
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_clusters and ok_tp)

    report = {
        "rule": 35, "seed": args.seed,
        "attack_ms_clusters": {
            "pad_slow_median_ms": med_pad, "pad_all_ms": atk_pad,
            "pluck_sharp_median_ms": med_sharp, "pluck_all_ms": atk_sharp,
            "before_muddy_mel_median_ms": med_muddy,
        },
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_35_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 35 (seed={args.seed}) attack clusters: pad={med_pad} ms vs sharp={med_sharp} ms "
          f"(before muddy mel={med_muddy} ms) | crest: {m_before['crest_factor_db']}->{m_after['crest_factor_db']} dB | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

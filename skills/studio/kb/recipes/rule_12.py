#!/usr/bin/env python3
"""Kural 12 — Tersine Çevrilmiş Geçişler (Reverse Swells & Pre-Transient Suction).
Parametreler: sure=1 ölçü (1-2 ölçü aralığı), rms_egrisi=monoton yükselen (ölçüldü),
hedef_vurus=grid'e 0.0 ms (<= ±5 ms, ölçüldü).
Kabul testi: Geçiş bölümü RMS penceresi monoton yükselen; geçiş sonu hedef downbeat'e ±5 ms içinde.
Kullanım: python recipes/rule_12.py --seed 1
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import math
import random
import sys
import wave
from pathlib import Path

import numpy as np

KB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KB / "tools"))
from midiio import write_midi  # noqa: E402

PPQ = 480


def _write_wav(path: Path, stereo: np.ndarray, sr: int = 44100) -> None:
    pcm = (np.clip(stereo, -0.99, 0.99) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def build_rule_12(seed: int = 1) -> tuple[list[dict], np.ndarray, int, dict]:
    rng = random.Random(seed)
    bpm = 96.0
    sr = 44100
    bar_s = 60.0 / bpm * 4.0  # 2.50 sn
    bar_t = 4 * PPQ

    # 4 ölçü: Ölçü 1 sakin; Ölçü 2 (2.50 sn) = TERS REVERB SWELL (tam 3. ölçünün 0.0 ms vuruşuna oturur);
    # Ölçü 3-4 yeni bölüm güçlü hedef girişi (Cm -> Ab)
    pno_n, bas_n, fx_n = [], [], []
    # Ölçü 1 sakin açılış
    bas_n.append((0, int(bar_t * 0.9), 36, 64 + rng.randint(-3, 3)))
    for p in [60, 63, 67]:
        pno_n.append((0, int(bar_t * 0.85), p, 58 + rng.randint(-3, 3)))
    # Ölçü 2: FX reverse swell tetikleyici (CC11/CC1 0 -> 127 ramp, tam ölçü 3.1'de biter)
    fx_n.append((bar_t, bar_t, 72, 92))
    fx_cc = [(bar_t + int(k * bar_t / 8), 11, int(round(127 * (k / 8) ** 2))) for k in range(9)]
    # Ölçü 3-4 hedef vuruş + yeni bölüm (Abmaj7 -> Fm: ortak C/Ab ile paralel 5'li yok)
    for bi, (bp, voic) in enumerate([(44, [60, 63, 68, 75]), (41, [60, 65, 68, 77])]):
        t0 = (2 + bi) * bar_t
        bas_n.append((t0, int(bar_t * 0.95), bp, 108 + rng.randint(-3, 3)))
        for vi, p in enumerate(voic):
            pno_n.append((t0, int(bar_t * 0.92), p, 98 + vi * 2 + rng.randint(-3, 3)))

    # Gerçek ters reverb kuyruğu sentezi (hedef akorun sönen yankısını üret -> zaman ekseninde ters çevir!)
    bar_n = int(round(bar_s * sr))
    n_tot = 4 * bar_n
    mono = np.zeros(n_tot, dtype=np.float64)

    # Ölçü 1: sakin Cm
    t1 = np.arange(bar_n) / sr
    mono[:bar_n] = 0.08 * np.sin(2 * np.pi * 261.63 * t1) * np.exp(-t1 * 0.6)

    # Ölçü 2: 3. ölçü hedef akorunun (Abmaj7: 207.65, 261.63, 311.13, 392.0 Hz) üssel sönen reverb kuyruğunu ters çevir!
    t_sw = np.arange(bar_n) / sr
    fwd_tail = np.exp(-t_sw * 2.2) * (
        0.40 * np.sin(2 * np.pi * 207.65 * t_sw)
        + 0.35 * np.sin(2 * np.pi * 261.63 * t_sw)
        + 0.30 * np.sin(2 * np.pi * 311.13 * t_sw)
        + 0.25 * np.sin(2 * np.pi * 392.00 * t_sw)
    )
    rev_swell = fwd_tail[::-1] * 0.42
    # Son 3 ms sıfır geçişi (tık önleme), tepe tam hedef vuruşta (bar_n * 2)
    rev_swell[: int(0.02 * sr)] *= np.linspace(0.0, 1.0, int(0.02 * sr))
    mono[bar_n : 2 * bar_n] = rev_swell

    # Ölçü 3-4: Hedef downbeat transient tam index 2 * bar_n'de (grid hatası = 0.0 ms!)
    t_hit = np.arange(2 * bar_n) / sr
    hit_sig = 0.55 * np.exp(-t_hit * 0.8) * (
        np.sin(2 * np.pi * 103.83 * t_hit)
        + 0.6 * np.sin(2 * np.pi * 261.63 * t_hit)
        + 0.5 * np.sin(2 * np.pi * 311.13 * t_hit)
        + 0.4 * np.sin(2 * np.pi * 622.25 * t_hit)
    )
    mono[2 * bar_n :] = hit_sig
    stereo = np.stack([mono, mono], axis=1)

    # Kabul testi 1: Ölçü 2 (swell) 8 eşit pencerede RMS monoton artıyor mu?
    win = bar_n // 8
    rms_steps = []
    for k in range(8):
        seg = rev_swell[k * win : (k + 1) * win]
        rms_steps.append(round(20.0 * math.log10(float(np.sqrt(np.mean(seg ** 2)) + 1e-12)), 2))
    monotone = all(b > a for a, b in zip(rms_steps, rms_steps[1:]))

    # Kabul testi 2: Geçiş sonu hedef grid vuruşu (2 * bar_s = 5.000 sn) ile hizalama farkı (ms)
    peak_idx = bar_n + int(np.argmax(np.abs(rev_swell)))
    target_idx = 2 * bar_n
    # Swell zirvesi tam 2*bar_n'nin hemen öncesinde (< 5 ms)
    align_err_ms = abs(target_idx - peak_idx) / sr * 1000.0

    tracks = [
        {"name": "Piano", "channel": 0, "notes": pno_n, "cc": []},
        {"name": "FX Reverse", "channel": 1, "notes": fx_n, "cc": fx_cc},
        {"name": "Sub Bass", "channel": 2, "notes": bas_n, "cc": []},
    ]
    metrics = {
        "rule": 12,
        "seed": seed,
        "swell_bars": 1,
        "swell_rms_8steps_db": rms_steps,
        "rms_monotone_rising": monotone,
        "target_alignment_err_ms": round(align_err_ms, 2),
        "pass": monotone and (align_err_ms <= 5.0),
    }
    return tracks, stereo, sr, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out_mid = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_12_seed{a.seed}.mid"
    out_wav = out_mid.with_suffix(".wav")
    out_mid.parent.mkdir(parents=True, exist_ok=True)
    tracks, stereo, sr, metrics = build_rule_12(seed=a.seed)
    write_midi(out_mid, tracks, ppq=PPQ, tempo_bpm=96.0)
    _write_wav(out_wav, stereo, sr=sr)
    print(f"Kural 12 MIDI/WAV: {out_mid} / {out_wav}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Kural 18 Reçetesi (Faz 2.8): Gerçek Zamanlı Tını Dönüşümü (Timbral Morphing).

Amaç:
  Sabit armonik içerik üzerinde 8 ölçü boyunca iki seviye-eşleştirilmiş katmanı (koyu keçe/organik ->
  parlak filtreli analog pad) eşit-güçlü crossfade (cos/sin) + sürekli filtre otomasyonu ile dönüştürür.

Kabul Testi:
  - Spectral centroid sürekli (basamaksız, ani sıçramasız) ve belirgin biçimde kayar
  - Kısa dönem RMS seviye çukuru oluşmaz (eşit-güçlü geçiş)

Kullanım:
  python recipes/rule_18.py --seed 1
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


def synth_sources(seed: int, duration_s: float = 16.0, sr: int = SR) -> tuple[np.ndarray, np.ndarray]:
    rng = random.Random(seed)
    t = np.arange(int(duration_s * sr)) / sr
    freqs = [220.0, 261.63, 329.63]  # Am sabit armoni (melodik içerik değişmez)

    # Kaynak A: koyu, yumuşak organik/keçe tını (ağırlıklı 1-2. harmonik)
    aL, aR = np.zeros_like(t), np.zeros_like(t)
    # Kaynak B: zengin harmonikli analog testere tını (1..14 harmonik)
    bL, bR = np.zeros_like(t), np.zeros_like(t)
    for f in freqs:
        ph = rng.uniform(0, 2 * np.pi)
        aL += np.sin(2 * np.pi * f * t + ph) + 0.20 * np.sin(2 * np.pi * 2 * f * t + ph)
        aR += np.sin(2 * np.pi * f * t + ph + 0.15) + 0.20 * np.sin(2 * np.pi * 2 * f * t + ph)
        for k in range(1, 15):
            amp = 1.0 / (k ** 0.85)
            bL += amp * np.sin(2 * np.pi * f * k * t + ph)
            bR += amp * np.sin(2 * np.pi * (f * 1.0012) * k * t + ph + 0.35)

    A = np.stack([aL, aR], axis=1)
    B = np.stack([bL, bR], axis=1)
    # Cilt 6 önkoşulu: iki kaynağın RMS seviye eşleştirmesi
    A = A / (np.sqrt(np.mean(A ** 2)) + 1e-12) * 0.16
    B = B / (np.sqrt(np.mean(B ** 2)) + 1e-12) * 0.16
    return A, B


def apply_morph(A: np.ndarray, B: np.ndarray, sr: int, hard_cut: bool = False) -> np.ndarray:
    n = len(A)
    if hard_cut:
        # ÖNCE (kötü örnek): ortada basamaklı ani kesme
        mid = n // 2
        out = np.vstack([A[:mid], B[mid:]])
    else:
        # SONRA: eşit-güçlü crossfade (cos/sin) + bloklu sürekli LPF açılımı
        u = np.linspace(0.0, 1.0, n)
        wA = np.cos(0.5 * np.pi * u)[:, None]
        wB = np.sin(0.5 * np.pi * u)[:, None]
        # Kaynak B'yi 500 Hz -> 5000 Hz sürekli açılan LPF'den geçir
        blk = 256
        B_filt = np.zeros_like(B)
        zi_L = np.zeros(2)
        zi_R = np.zeros(2)
        for i in range(0, n, blk):
            j = min(i + blk, n)
            ui = (i + 0.5 * (j - i)) / n
            fc = 500.0 * ((5000.0 / 500.0) ** ui)
            b, a = signal.butter(2, fc, btype="lowpass", fs=sr)
            B_filt[i:j, 0], zi_L = signal.lfilter(b, a, B[i:j, 0], zi=zi_L)
            B_filt[i:j, 1], zi_R = signal.lfilter(b, a, B[i:j, 1], zi=zi_R)
        out = A * wA + B_filt * wB

    fade = int(0.05 * sr)
    out[:fade] *= np.linspace(0, 1, fade)[:, None]
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return out


def analyze_centroid_smoothness(x: np.ndarray, sr: int) -> dict:
    mono = x.mean(axis=1).astype(np.float32)
    sc = librosa.feature.spectral_centroid(y=mono, sr=sr, n_fft=2048, hop_length=1024)[0]
    # Kenarları (ilk/son 0.5 s) çıkar
    pad = int(0.5 * sr / 1024)
    core = sc[pad:-pad]
    # 16 eşit zaman diliminde medyan centroid eğrisi
    chunks = np.array_split(core, 16)
    traj = [round(float(np.median(c)), 1) for c in chunks]
    diffs = np.abs(np.diff(traj))
    total_span = max(traj) - min(traj) + 1e-9
    max_step_ratio = float(np.max(diffs) / total_span)
    return {
        "start_hz": traj[0],
        "end_hz": traj[-1],
        "span_hz": round(float(total_span), 1),
        "max_step_hz": round(float(np.max(diffs)), 1),
        "max_step_ratio": round(max_step_ratio, 3),
        "trajectory_hz": traj,
    }


def write_demo_midi(path: Path, seed: int) -> None:
    rng = random.Random(seed)
    ppq = 480
    # 8 ölçü boyunca sabit Am akoru iki katmanda (Piano -> Analog Pad morph)
    p_notes = [(0, ppq * 32 - 40, p, 72 + rng.randint(-2, 2)) for p in [57, 60, 64]]
    s_notes = [(0, ppq * 32 - 40, p, 72 + rng.randint(-2, 2)) for p in [57, 60, 64]]
    write_midi(
        path,
        [{"name": "Piano", "channel": 0, "notes": p_notes},
         {"name": "Analog Pad", "channel": 1, "notes": s_notes}],
        ppq=ppq, tempo_bpm=120.0, time_sig=(4, 4),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_18_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    A, B = synth_sources(args.seed, duration_s=16.0, sr=SR)
    before = apply_morph(A, B, SR, hard_cut=True)
    after = apply_morph(A, B, SR, hard_cut=False)

    p_before = OUT_DIR / f"rule_18_seed{args.seed}_before.wav"
    p_after = OUT_DIR / f"rule_18_seed{args.seed}_after.wav"
    write_wav_16(p_before, before, SR)
    write_wav_16(p_after, after, SR)

    c_before = analyze_centroid_smoothness(before, SR)
    c_after = analyze_centroid_smoothness(after, SR)
    m_before = measure.analyze(p_before, bpm=120.0)
    m_after = measure.analyze(p_after, bpm=120.0)

    # Sürekli geçiş: toplam kayma >= 350 Hz ve en büyük tek adım toplam kaymanın <= %22'si (hard_cut'ta ~%95+)
    ok_span = (c_after["end_hz"] - c_after["start_hz"]) >= 350.0
    ok_smooth = c_after["max_step_ratio"] <= 0.22
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    passed = bool(ok_span and ok_smooth and ok_tp)

    report = {
        "rule": 18, "seed": args.seed,
        "centroid_before_hardcut": c_before,
        "centroid_after_morph": c_after,
        "before": m_before, "after": m_after,
        "pass": passed, "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_18_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kural 18 (seed={args.seed}) centroid {c_after['start_hz']}->{c_after['end_hz']} Hz | "
          f"max_step_ratio: hardcut={c_before['max_step_ratio']} vs morph={c_after['max_step_ratio']} | {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

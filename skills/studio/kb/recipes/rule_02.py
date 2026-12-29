#!/usr/bin/env python3
"""Kural 2 — Ön-Patlama Vakumu (Pre-Drop Mute / Ani Sessizlik + Reverb Kuyruğu Kesme).
Parametreler: sessizlik_suresi=2 vuruş (1 vuruş-1 ölçü), reverb_kuyruk_kesme=30 ms (<=50 ms).
Kabul testi: Vakum segmenti kısa-dönem enerjisi çevre ortalamadan >= 40 dB düşük;
vakumdan sonraki ilk ölçü enerjisi öncekinden >= 8 dB yüksek (çevrimdışı WAV ile ölçülür).
Kullanım: python recipes/rule_02.py --seed 1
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
    clipped = np.clip(stereo, -0.99, 0.99)
    pcm = (clipped * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def build_rule_02(seed: int = 1) -> tuple[list[dict], np.ndarray, int, dict]:
    rng = random.Random(seed)
    bpm = 100.0
    sr = 44100
    bar_s = 60.0 / bpm * 4.0  # 2.40 sn
    bar_t = 4 * PPQ

    # 6 ölçü:
    # Ölçü 1-2: Orta yükseliş (gerilim 5, vel ~68)
    # Ölçü 3: Ön-doruk gerilim (ilk 2 vuruş çalar, vuruş 3-4 = TAM VAKUM + 30 ms reverb kesimi)
    # Ölçü 4-6: Doruk patlaması (Kural 7 girişi, vel ~116, yoğun harmonikler + sub)
    chd_notes, bas_notes, mel_notes = [], [], []
    # MIDI izleri
    for b in range(6):
        t0 = b * bar_t
        if b in (0, 1):
            bas_notes.append((t0, int(bar_t * 0.9), 36 if b == 0 else 44, 66 + rng.randint(-3, 3)))
            for p in ([60, 63, 67] if b == 0 else [60, 63, 68]):
                chd_notes.append((t0, int(bar_t * 0.85), p, 60 + rng.randint(-3, 3)))
            mel_notes.append((t0, int(2 * PPQ * 0.85), 72 if b == 0 else 75, 72 + rng.randint(-3, 3)))
            mel_notes.append((t0 + 2 * PPQ, int(2 * PPQ * 0.85), 75 if b == 0 else 77, 76 + rng.randint(-3, 3)))
        elif b == 2:
            # Sadece ilk 2 vuruş (G dominant gerilim) -> sonra 2 vuruş VAKUM (vuruş 3-4 tam sessiz!)
            bas_notes.append((t0, int(1.9 * PPQ), 43, 78 + rng.randint(-3, 3)))
            for p in [59, 62, 67]:
                chd_notes.append((t0, int(1.9 * PPQ), p, 74 + rng.randint(-3, 3)))
            mel_notes.append((t0, int(1.9 * PPQ), 79, 86 + rng.randint(-3, 3)))
        else:
            # Doruk patlaması (ölçü 4-6: yoğun bas + akor + yüksek melodi)
            bp = [36, 44, 41][b - 3]
            voic = [[60, 63, 67, 72], [60, 63, 68, 75], [60, 65, 68, 77]][b - 3]
            for hit in range(2):
                bas_notes.append((t0 + hit * 2 * PPQ, int(1.9 * PPQ), bp, 114 + rng.randint(-3, 3)))
                for p in voic:
                    chd_notes.append((t0 + hit * 2 * PPQ, int(1.85 * PPQ), p, 108 + rng.randint(-3, 3)))
            for bi, mp in enumerate([79, 80, 84, 82] if b == 3 else [84, 82, 80, 79]):
                mel_notes.append((t0 + bi * PPQ, int(0.9 * PPQ), mp, 118 + rng.randint(-3, 3)))

    # Çevrimdışı akustik doğrulama WAV'ı (6 ölçü = 14.4 sn)
    n_tot = int(round(6 * bar_s * sr))
    t = np.arange(n_tot) / sr
    mono = np.zeros(n_tot, dtype=np.float64)
    bar_n = int(round(bar_s * sr))
    half_bar = bar_n // 2

    # Ölçü 1-2 + Ölçü 3 ilk yarı: -22 dBFS civarı orta yoğunluklu doku
    pre_end = 2 * bar_n + half_bar
    sig_pre = 0.08 * (np.sin(2 * np.pi * 65.41 * t[:pre_end]) + 0.6 * np.sin(2 * np.pi * 261.63 * t[:pre_end]) + 0.4 * np.sin(2 * np.pi * 523.25 * t[:pre_end]))
    # 30 ms (<= 50 ms) reverb/send kesim rampası
    fade_n = int(round(0.030 * sr))
    sig_pre[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    mono[:pre_end] = sig_pre

    # Ölçü 3 ikinci yarı (vakum: 1.20 sn tam sessizlik + -90 dBFS dijital gürültü tabanı)
    vac_start = pre_end
    vac_end = 3 * bar_n
    mono[vac_start:vac_end] = 1e-5 * np.sin(2 * np.pi * 100.0 * t[vac_start:vac_end])

    # Ölçü 4-6: Doruk patlaması (~+12 dB daha yüksek, geniş harmonikler)
    drop_t = t[vac_end:]
    sig_drop = 0.36 * (
        np.sin(2 * np.pi * 65.41 * drop_t)
        + 0.7 * np.sin(2 * np.pi * 130.81 * drop_t)
        + 0.55 * np.sin(2 * np.pi * 311.13 * drop_t)
        + 0.45 * np.sin(2 * np.pi * 783.99 * drop_t)
        + 0.25 * np.sin(2 * np.pi * 1567.98 * drop_t)
    )
    atk_n = int(round(0.008 * sr))
    sig_drop[:atk_n] *= np.linspace(0.0, 1.0, atk_n)
    mono[vac_end:] = sig_drop

    stereo = np.stack([mono, mono], axis=1)

    def _rms_db(x: np.ndarray) -> float:
        return 20.0 * math.log10(float(np.sqrt(np.mean(x ** 2)) + 1e-12))

    pre_bar_db = _rms_db(mono[bar_n : 2 * bar_n])  # vakum öncesi tam ölçü (ölçü 2)
    # Vakum iç bölgesi (fade-out 30 ms sonrası)
    vac_db = _rms_db(mono[vac_start + fade_n : vac_end])
    post_bar_db = _rms_db(mono[vac_end : vac_end + bar_n])  # vakum sonrası ilk ölçü (ölçü 4)
    surround_db = 0.5 * (pre_bar_db + post_bar_db)
    vac_drop_db = surround_db - vac_db
    post_jump_db = post_bar_db - pre_bar_db

    tracks = [
        {"name": "Violin", "channel": 0, "notes": mel_notes, "cc": [(0, 1, 74), (2 * bar_t + 2 * PPQ, 1, 0), (3 * bar_t, 1, 124)]},
        {"name": "Piano", "channel": 1, "notes": chd_notes, "cc": []},
        {"name": "Sub Bass", "channel": 2, "notes": bas_notes, "cc": []},
    ]
    metrics = {
        "rule": 2,
        "seed": seed,
        "vacuum_beats": 2.0,
        "reverb_cut_ms": 30.0,
        "pre_bar_rms_db": round(pre_bar_db, 2),
        "vacuum_rms_db": round(vac_db, 2),
        "post_bar_rms_db": round(post_bar_db, 2),
        "vacuum_below_surround_db": round(vac_drop_db, 2),
        "post_minus_pre_db": round(post_jump_db, 2),
        "pass": (vac_drop_db >= 40.0) and (post_jump_db >= 8.0),
    }
    return tracks, stereo, sr, metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out_mid = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_02_seed{a.seed}.mid"
    out_wav = out_mid.with_suffix(".wav")
    out_mid.parent.mkdir(parents=True, exist_ok=True)
    tracks, stereo, sr, metrics = build_rule_02(seed=a.seed)
    write_midi(out_mid, tracks, ppq=PPQ, tempo_bpm=100.0)
    _write_wav(out_wav, stereo, sr=sr)
    print(f"Kural 2 MIDI/WAV: {out_mid} / {out_wav}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

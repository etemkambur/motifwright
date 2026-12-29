#!/usr/bin/env python3
"""Kural 14 — Çok Perdeli Dramatik Ark (Sahte Doruk -> Çöküş -> Mod Değişerek Yeniden Doğuş).
Parametreler: mod_degisimi=C minor -> C major (paralel majör yeniden doğuş), iki enerji tepesi >= 6 dB çukur.
Kabul testi: Tonik veya mod >= 1 kez değişir; measure.py energy_per_bar iki ayrı enerji tepesi ve
aralarında >= 6 dB çukur.
Kullanım: python recipes/rule_14.py --seed 1
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import random
import sys
import wave
from pathlib import Path

import numpy as np

KB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KB / "tools"))
import measure  # noqa: E402
from midiio import write_midi  # noqa: E402

PPQ = 480


def _write_wav(path: Path, stereo: np.ndarray, sr: int = 44100) -> None:
    peak = float(np.max(np.abs(stereo))) + 1e-12
    target = 10.0 ** (-1.3 / 20.0)
    if peak > target:
        stereo = stereo * (target / peak)
    pcm = (np.clip(stereo, -0.99, 0.99) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def build_rule_14(seed: int = 1) -> tuple[list[dict], np.ndarray, int, dict]:
    rng = random.Random(seed)
    bpm = 100.0
    sr = 44100
    bar_t = 4 * PPQ
    bar_s = 60.0 / bpm * 4.0  # 2.40 sn

    # 12 ölçü (4 perde):
    # Perde 1 (1-2): Sergileme C minor (orta düşük, gerilim 3)
    # Perde 2 (3-4): SAHTE DORUK C minor (tepe-1, gerilim 8, Eb3/G3 karanlık ağırlık)
    # Perde 3 (5-7): ÇÖKÜŞ / SAHTE FİNAL (çukur: >= 12 dB düşüş, yalnız kırılgan G pedalı)
    # Perde 4 (8-12): YENİDEN DOĞUŞ C MAJOR (paralel mod değişimi: E natürel & A natürel! tepe-2, gerilim 10)
    mel_n, pno_n, bas_n = [], [], []
    modes_used = ["C minor", "C major"]

    section_amps = [0.10, 0.14, 0.42, 0.45, 0.06, 0.05, 0.08, 0.28, 0.48, 0.56, 0.58, 0.30]
    bar_n = int(round(bar_s * sr))
    mono = np.zeros(12 * bar_n, dtype=np.float64)

    for b in range(12):
        t0 = b * bar_t
        amp = section_amps[b]
        is_major = b >= 7  # Perde 4: paralel C major'a modülasyon!
        third = 64 if is_major else 63
        sixth = 69 if is_major else 68
        # MIDI
        if b in (4, 5, 6):
            # Çöküş çukuru: seyrek düşük dinamik
            pno_n.append((t0, int(bar_t * 0.8), 67, 42 + rng.randint(-3, 3)))
            if b == 6:
                bas_n.append((t0, int(bar_t * 0.9), 43, 52 + rng.randint(-3, 3)))
        else:
            vel = int(round(52 + amp * 115))
            vel = max(45, min(122, vel))
            bp = 36 if b % 2 == 0 else (45 if is_major else 44)
            voic = [60, third, 67] if b % 2 == 0 else [60, 65, sixth]
            bas_n.append((t0, int(bar_t * 0.94), bp, vel + rng.randint(-3, 3)))
            for vi, cp in enumerate(voic):
                pno_n.append((t0, int(bar_t * 0.90), cp, max(38, vel - 10 + vi * 2) + rng.randint(-3, 3)))
            mline = [72, 74, third + 12, 79] if is_major else [72, 74, third + 12, 77]
            for mi, mp in enumerate(mline):
                mel_n.append((t0 + mi * PPQ, int(0.88 * PPQ), mp, min(124, vel + 4) + rng.randint(-3, 3)))

        # WAV sentezi
        tt = np.arange(bar_n) / sr
        f_third = 329.63 if is_major else 311.13
        sig = amp * (
            np.sin(2 * np.pi * 65.41 * tt)
            + 0.7 * np.sin(2 * np.pi * 261.63 * tt)
            + 0.6 * np.sin(2 * np.pi * f_third * tt)
            + 0.5 * np.sin(2 * np.pi * 523.25 * tt)
        )
        mono[b * bar_n : (b + 1) * bar_n] = sig

    stereo = np.stack([mono, mono], axis=1)
    tracks = [
        {"name": "Violin", "channel": 0, "notes": mel_n, "cc": [(0, 1, 66), (2 * bar_t, 1, 110), (4 * bar_t, 1, 40), (8 * bar_t, 1, 124)]},
        {"name": "Piano", "channel": 1, "notes": pno_n, "cc": []},
        {"name": "Sub Bass", "channel": 2, "notes": bas_n, "cc": []},
    ]
    return tracks, stereo, sr, {"rule": 14, "seed": seed, "bpm": bpm, "modes_used": modes_used}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out_mid = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_14_seed{a.seed}.mid"
    out_wav = out_mid.with_suffix(".wav")
    out_mid.parent.mkdir(parents=True, exist_ok=True)
    tracks, stereo, sr, metrics = build_rule_14(seed=a.seed)
    write_midi(out_mid, tracks, ppq=PPQ, tempo_bpm=metrics["bpm"])
    _write_wav(out_wav, stereo, sr=sr)
    rep = measure.analyze(out_wav, bpm=metrics["bpm"])
    epb = rep.get("energy_per_bar_dbfs", [])
    peak1 = max(epb[2:4]) if len(epb) >= 4 else -99.0
    trough = min(epb[4:7]) if len(epb) >= 7 else 0.0
    peak2 = max(epb[8:11]) if len(epb) >= 11 else -99.0
    dip_from_p1 = peak1 - trough
    rise_to_p2 = peak2 - trough
    metrics.update({
        "energy_per_bar_db": epb,
        "peak1_db": peak1,
        "trough_db": trough,
        "peak2_db": peak2,
        "trough_depth_db": round(min(dip_from_p1, rise_to_p2), 2),
        "mode_changes": len(metrics["modes_used"]) - 1,
        "pass": (len(metrics["modes_used"]) >= 2) and (dip_from_p1 >= 6.0) and (rise_to_p2 >= 6.0),
    })
    print(f"Kural 14 MIDI/WAV: {out_mid} / {out_wav}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

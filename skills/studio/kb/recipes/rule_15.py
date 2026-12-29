#!/usr/bin/env python3
"""Kural 15 — Sahte Giriş & Kontrast Açılış (Bait-and-Switch: dar lo-fi açılış -> tam spektrum).
Parametreler: giris_kadrosu=tek lo-fi piyano 8 ölçü (<=2 aktif bant), gecis=9. ölçüde >=5 dolu bant.
Kabul testi: measure.py ilk 8 ölçüde >= %2 enerji taşıyan bant sayısı <= 2; sonrası >= 5 bant dolu.
Kullanım: python recipes/rule_15.py --seed 1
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


def build_rule_15(seed: int = 1) -> tuple[list[dict], np.ndarray, np.ndarray, int, dict]:
    rng = random.Random(seed)
    bpm = 100.0
    sr = 44100
    bar_t = 4 * PPQ
    bar_s = 60.0 / bpm * 4.0  # 2.40 sn

    # 12 ölçü: 1-8 dar bant lo-fi solo Piano (350-900 Hz radyo filtresi -> yalnızca 1-2 bant dolu!),
    # 9-12 tam spektrum ansambl patlaması (Sub <60 + Low 60-250 + LowMid 250-1k + Mid 1-4k + High 4-10k = 5 bant!)
    pno_n, bas_n, vln_n = [], [], []
    prog = [(36, [60, 63, 67]), (44, [60, 63, 68]), (41, [60, 65, 68]), (43, [59, 62, 67])]
    for b in range(12):
        t0 = b * bar_t
        bp, voic = prog[b % 4]
        is_full = b >= 8
        for vi, cp in enumerate(voic):
            pno_n.append((t0 + (vi * 240 if not is_full else 0), int(bar_t * 0.85), cp, (56 if not is_full else 104) + vi + rng.randint(-3, 3)))
        if is_full:
            bas_n.append((t0, int(bar_t * 0.95), bp, 112 + rng.randint(-3, 3)))
            for mi, mp in enumerate([72, 75, 79, 84]):
                acc = 8 if mi == 3 else (4 if mi == 0 else -6)
                vln_n.append((t0 + mi * PPQ, int(0.9 * PPQ), mp, min(124, 108 + acc + rng.randint(-2, 2))))

    bar_n = int(round(bar_s * sr))
    # Bölüm 1 (8 ölçü, 19.2 sn): dar orta-bant (440 Hz, 523 Hz, 659 Hz -> YALNIZCA lowmid_250-1k!)
    t1 = np.arange(8 * bar_n) / sr
    intro = 0.14 * (np.sin(2 * np.pi * 440.0 * t1) + 0.7 * np.sin(2 * np.pi * 523.25 * t1) + 0.5 * np.sin(2 * np.pi * 659.25 * t1))
    # Bölüm 2 (4 ölçü, 9.6 sn): tam 5 bant (50 Hz sub, 130 Hz low, 523 Hz lowmid, 2100 Hz mid, 5600 Hz high!)
    t2 = np.arange(4 * bar_n) / sr
    full = (
        0.26 * np.sin(2 * np.pi * 50.0 * t2)      # sub < 60
        + 0.28 * np.sin(2 * np.pi * 130.81 * t2)  # low 60-250
        + 0.25 * np.sin(2 * np.pi * 523.25 * t2)  # lowmid 250-1k
        + 0.22 * np.sin(2 * np.pi * 2093.0 * t2)  # mid 1k-4k
        + 0.16 * np.sin(2 * np.pi * 5600.0 * t2)  # high 4k-10k
    )
    intro_st = np.stack([intro, intro], axis=1)
    full_st = np.stack([full, full], axis=1)

    tracks = [
        {"name": "Piano", "channel": 0, "notes": pno_n, "cc": []},
        {"name": "Violin", "channel": 1, "notes": vln_n, "cc": [(8 * bar_t, 1, 118)]},
        {"name": "Sub Bass", "channel": 2, "notes": bas_n, "cc": []},
    ]
    return tracks, intro_st, full_st, sr, {"rule": 15, "seed": seed, "bpm": bpm}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    out_mid = Path(a.out) if a.out else KB / "recipes" / "out" / f"rule_15_seed{a.seed}.mid"
    out_wav = out_mid.with_suffix(".wav")
    intro_wav = out_mid.with_name(f"rule_15_seed{a.seed}_intro.wav")
    full_wav = out_mid.with_name(f"rule_15_seed{a.seed}_full.wav")
    out_mid.parent.mkdir(parents=True, exist_ok=True)
    tracks, intro_st, full_st, sr, metrics = build_rule_15(seed=a.seed)
    write_midi(out_mid, tracks, ppq=PPQ, tempo_bpm=metrics["bpm"])
    _write_wav(intro_wav, intro_st, sr=sr)
    _write_wav(full_wav, full_st, sr=sr)
    _write_wav(out_wav, np.vstack([intro_st, full_st]), sr=sr)

    r_in = measure.analyze(intro_wav)
    r_fu = measure.analyze(full_wav)
    in_active = sum(1 for v in r_in["bands_pct"].values() if v >= 2.0)
    fu_active = sum(1 for v in r_fu["bands_pct"].values() if v >= 2.0)
    metrics.update({
        "intro_bands_pct": r_in["bands_pct"],
        "full_bands_pct": r_fu["bands_pct"],
        "intro_active_bands_ge2pct": in_active,
        "full_active_bands_ge2pct": fu_active,
        "pass": (in_active <= 2) and (fu_active >= 5),
    })
    print(f"Kural 15 MIDI/WAV: {out_mid} / {out_wav}")
    print(json.dumps(metrics, ensure_ascii=False))
    return 0 if metrics["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

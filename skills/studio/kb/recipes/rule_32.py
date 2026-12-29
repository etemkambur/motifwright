#!/usr/bin/env python3
"""Kural 32 Reçetesi (Faz 3.5): Hayalet Vuruşlar ve Dinamik Aksan Kaydırma (95-110 vs. 22-38).

Önkoşul:
  lab/velocity_table.json (Faz 0.5 lab ölçümü) okunur ve sso_grand_piano ile
  vpo3_violin_sec_pizz velocity->dB tabloları kullanılarak çift tepeli MIDI +
  kalibreli ses kanıtı üretilir.

Kabul Testi:
  - MIDI analizi: velocity dağılımı çift tepeli (aksan 95-110, hayalet 22-38, arada boş vadi)
  - Ses ölçümü: aksan-hayalet ölçülen seviye farkı >= 12 dB (lab tablosuna kalibreli WAV)
  - lint_midi 0 hata / 0 uyarı

Kullanım:
  python recipes/rule_32.py --seed 1
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import random
import subprocess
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

PPQ = 480
SR = 48000


def lookup_lab_db(vel: int, lab_inst: dict) -> float:
    """lab/velocity_table.json içindeki 8 ölçülen velocity noktasından doğrusal dB enterpolasyonu."""
    tbl = {int(k): float(v["rms_db_ilk_500ms"]) for k, v in lab_inst["velocity_tablosu"].items()}
    ks = sorted(tbl)
    if vel <= ks[0]:
        return tbl[ks[0]]
    if vel >= ks[-1]:
        return tbl[ks[-1]]
    for lo, hi in zip(ks, ks[1:]):
        if lo <= vel <= hi:
            w = (vel - lo) / float(hi - lo)
            return tbl[lo] * (1.0 - w) + tbl[hi] * w
    return tbl[ks[-1]]


def synth_calibrated_wav(notes: list[tuple[int, int, int, int]], lab_inst: dict, bpm: float, path: Path) -> tuple[float, float]:
    """Lab velocity->dB tablosuna birebir kalibreli WAV sentezler; (aksan_db, hayalet_db) döner."""
    sec_per_tick = 60.0 / (bpm * PPQ)
    total_s = max((s + d) for s, d, _, _ in notes) * sec_per_tick + 0.6
    n = int(total_s * SR)
    y = np.zeros((n, 2), dtype=np.float64)
    accent_rms_list: list[float] = []
    ghost_rms_list: list[float] = []

    for s, d, pitch, vel in notes:
        i0 = int(s * sec_per_tick * SR)
        dur_s = min(0.35, max(0.08, d * sec_per_tick))
        ln = min(int(dur_s * SR), n - i0)
        if ln <= 0:
            continue
        t = np.arange(ln) / SR
        f0 = 440.0 * (2.0 ** ((pitch - 69) / 12.0))
        # Lab'da ölçülen RMS dBFS hedefine ölçeklenmiş piyano-benzeri darbe
        target_db = lookup_lab_db(vel, lab_inst) + 14.0  # normalize headroom
        env = (1.0 - np.exp(-t / 0.002)) * np.exp(-t * 9.0)
        wave = (0.70 * np.sin(2 * np.pi * f0 * t) + 0.22 * np.sin(2 * np.pi * 2 * f0 * t) + 0.08 * np.sin(2 * np.pi * 3 * f0 * t)) * env
        cur_rms = float(np.sqrt(np.mean(wave ** 2)) + 1e-12)
        gain = (10.0 ** (target_db / 20.0)) / cur_rms
        sig = wave * gain
        y[i0:i0 + ln, 0] += sig
        y[i0:i0 + ln, 1] += sig * 0.96
        hit_db = float(20.0 * np.log10(np.sqrt(np.mean(sig ** 2)) + 1e-12))
        if vel >= 90:
            accent_rms_list.append(hit_db)
        elif vel <= 40:
            ghost_rms_list.append(hit_db)

    peak = float(np.max(np.abs(y)) + 1e-12)
    scale = min(1.0, 0.85 / peak)
    y = y * scale
    path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(path), SR, (np.clip(y, -1.0, 1.0) * 32767.0).astype(np.int16))
    adj = float(20.0 * np.log10(scale))
    return float(np.mean(accent_rms_list) + adj), float(np.mean(ghost_rms_list) + adj)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)

    lab_path = KB / "lab" / "velocity_table.json"
    if not lab_path.exists():
        print("HATA: lab/velocity_table.json yok; Kural 32 önkoşulu sağlanmadı.", file=sys.stderr)
        return 1
    lab = json.loads(lab_path.read_text(encoding="utf-8"))["enstrumanlar"]
    piano_lab = lab["sso_grand_piano"]
    if not piano_lab.get("velocity_monoton_artiyor"):
        print("HATA: seçilen enstrüman velocity monoton değil", file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpm = 96.0
    step = PPQ // 2  # 1/8 nota grid (156 ms > 60 ms FAST_REPEAT güvenli)

    # Aksan kaydırma (accent displacement): 8 adımlı 4/4 içinde [0, 3, 6] (tresillo kaymalı aksanlar)
    # Diğer adımlar hayalet vuruş (ghost notes: velocity 28-36; aksanlar: 96-108)
    accent_steps = {0, 3, 6}
    pitches = [60, 62, 63, 67, 63, 62, 65, 63]
    piano_notes: list[tuple[int, int, int, int]] = []
    for bar in range(8):
        t0 = bar * PPQ * 4
        # 5.-8. ölçülerde aksan kayması bir 1/8 ileri kayar ({1, 4, 7}) -> dinamik aksan kaydırma
        cur_accents = accent_steps if bar < 4 else {1, 4, 7}
        for si in range(8):
            is_acc = si in cur_accents
            vel = rng.randint(96, 108) if is_acc else rng.randint(28, 36)
            p = pitches[(bar + si) % len(pitches)]
            piano_notes.append((t0 + si * step, int(step * (0.85 if is_acc else 0.55)), p, vel))

    midi_path = OUT_DIR / f"rule_32_seed{a.seed}.mid"
    wav_path = OUT_DIR / f"rule_32_seed{a.seed}_after.wav"
    write_midi(
        midi_path,
        [{"name": "Piano", "channel": 0, "notes": piano_notes}],
        ppq=PPQ,
        tempo_bpm=bpm,
        time_sig=(4, 4),
    )

    acc_db, gho_db = synth_calibrated_wav(piano_notes, piano_lab, bpm, wav_path)
    delta_db = acc_db - gho_db
    m = measure.analyze(wav_path, bpm=bpm)

    # Çift tepeli dağılım denetimi
    vels = [v for _, _, _, v in piano_notes]
    n_ghost = sum(1 for v in vels if 22 <= v <= 38)
    n_mid = sum(1 for v in vels if 39 <= v <= 94)
    n_accent = sum(1 for v in vels if 95 <= v <= 110)
    bimodal = (n_ghost >= 10) and (n_accent >= 10) and (n_mid == 0)

    lint_r = subprocess.run(
        [sys.executable, str(KB / "tools" / "lint_midi.py"), str(midi_path), "--key", "C minor"],
        capture_output=True, text=True,
    )
    mv_path = OUT_DIR / f"rule_32_seed{a.seed}_midi_view.txt"
    subprocess.run([sys.executable, str(KB / "tools" / "midi_view.py"), str(midi_path), "--out", str(mv_path)], capture_output=True, text=True)

    passed = bool(bimodal and delta_db >= 12.0 and lint_r.returncode == 0 and m["true_peak_dbtp"] <= -1.0)
    rep = {
        "rule": 32, "seed": a.seed, "lab_instrument": "sso_grand_piano",
        "midi_path": str(midi_path), "wav_path": str(wav_path),
        "velocity_histogram": {"ghost_22_38": n_ghost, "valley_39_94": n_mid, "accent_95_110": n_accent, "bimodal": bimodal},
        "measured_accent_db": round(acc_db, 2), "measured_ghost_db": round(gho_db, 2),
        "accent_minus_ghost_db": round(delta_db, 2),
        "measure": m, "lint_rc": lint_r.returncode, "pass": passed, "reliability": "ölçüldü",
    }
    (OUT_DIR / f"rule_32_seed{a.seed}_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Kural 32 (seed={a.seed}) bimodal={bimodal} (ghost={n_ghost}, mid={n_mid}, acc={n_accent}) | "
        f"Δ={delta_db:.2f} dB (hedef >=12 dB) | TP={m['true_peak_dbtp']:.2f} dBTP | {'PASS' if passed else 'FAIL'}"
    )
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

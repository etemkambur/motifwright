#!/usr/bin/env python3
"""Kural 31 Reçetesi (Faz 3.4): Tempo Haritası İvme Eğrileri (Accelerando & Ritardando köprüleri).

Özellikler:
  - S-eğrisi (3u^2 - 2u^3) ile pürüzsüz accelerando (ölçü 5-8: 84 -> 108 BPM)
    ve final S-eğrisi ritardando (ölçü 13-16: 108 -> 76 BPM)
  - SMF Track 0 FF 51 03 tempo olayları + REAPER 7.86 TEMPOENVEX RPP örneği
  - Kabul testi: tempo olayları her köprüde monoton, lint_midi 0 hata/0 uyarı

Kullanım:
  python recipes/rule_31.py --seed 1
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

HERE = Path(__file__).resolve().parent
KB = HERE.parent
OUT_DIR = HERE / "out"
sys.path.insert(0, str(KB / "tools"))

from midiio import read_midi, write_midi  # noqa: E402

PPQ = 480


def s_curve(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 3.0 * u * u - 2.0 * u * u * u


def build_tempo_curve(start_tick: int, end_tick: int, bpm_a: float, bpm_b: float, steps: int = 16) -> list[tuple[int, float]]:
    pts: list[tuple[int, float]] = []
    for i in range(steps + 1):
        u = i / float(steps)
        t = int(round(start_tick + u * (end_tick - start_tick)))
        bpm = round(bpm_a + (bpm_b - bpm_a) * s_curve(u), 2)
        pts.append((t, bpm))
    return pts


def write_reaper_tempo_rpp(path: Path, tempo_points: list[tuple[int, float]], ppq: int = PPQ) -> None:
    """REAPER 7.86 TEMPOENVEX bloklu minimal proje dosyası (SetTempoTimeSigMarker karşılığı)."""
    # Tick -> yaklaşık saniye entegrasyonu
    lines = [
        '<REAPER_PROJECT 0.1 "7.86/win64" 1732530000',
        f'  TEMPO {tempo_points[0][1]:.2f} 4 4',
        '  TIMEBASE 1 1 0',
        '  <TEMPOENVEX',
        '    ACT 1 -1',
        '    VIS 1 0 1',
    ]
    sec = 0.0
    prev_t, prev_bpm = tempo_points[0]
    for idx, (t, bpm) in enumerate(tempo_points):
        if idx > 0:
            avg_bpm = 0.5 * (prev_bpm + bpm)
            sec += ((t - prev_t) / float(ppq)) * (60.0 / avg_bpm)
        # PT time bpm shape(0=linear) timesig
        lines.append(f'    PT {sec:.6f} {bpm:.2f} 0')
        prev_t, prev_bpm = t, bpm
    lines.extend([
        '  >',
        '  <NOTES 0 2',
        '    |Kural 31: S-egrisi accelerando (olcu 5-8: 84->108 BPM) ve ritardando (olcu 13-16: 108->76 BPM).',
        '    |Yalnizca lineer surum: oyun ici loop govdesinde yasak.',
        '  >',
        '>',
    ])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bar_ticks = PPQ * 4

    # 16 ölçülük lineer yapı:
    # Ölçü 1-4: sabit 84 BPM | Ölçü 5-8: S-eğrisi accelerando 84 -> 108 BPM
    # Ölçü 9-12: sabit 108 BPM | Ölçü 13-16: S-eğrisi ritardando 108 -> 76 BPM
    accel = build_tempo_curve(4 * bar_ticks, 8 * bar_ticks, 84.0, 108.0, steps=16)
    ritard = build_tempo_curve(12 * bar_ticks, 16 * bar_ticks, 108.0, 76.0, steps=16)
    tempo_changes = [(0, 84.0)] + accel + ritard

    # Tekrarlanan tick varsa son değeri tut
    dedup: dict[int, float] = {}
    for t, bpm in tempo_changes:
        dedup[t] = bpm
    tempo_changes = sorted(dedup.items())

    # C minör 16 ölçülük melodi + bas
    mel_motif = [60, 62, 63, 67, 65, 63, 62, 60]
    mel_notes = []
    bas_notes = []
    roots = [36, 44, 41, 43]
    for bar in range(16):
        t0 = bar * bar_ticks
        r = roots[bar % 4]
        base_v = 66 if bar < 4 else (78 if bar < 8 else (96 if bar < 12 else max(44, 88 - (bar - 12) * 12)))
        bas_notes.append((t0, int(bar_ticks * 0.92), r, max(36, base_v - 6 + rng.randint(-3, 3))))
        for beat in range(4):
            p = mel_motif[(bar * 2 + beat) % len(mel_motif)] + (12 if 8 <= bar < 12 else 0)
            vel = max(32, min(118, base_v + (6 if beat == 0 else -3) + rng.randint(-4, 4)))
            mel_notes.append((t0 + beat * PPQ, int(PPQ * 0.86), p, vel))

    midi_path = OUT_DIR / f"rule_31_seed{a.seed}.mid"
    rpp_path = OUT_DIR / f"rule_31_seed{a.seed}.RPP"
    write_midi(
        midi_path,
        [
            {"name": "Piano", "channel": 0, "notes": mel_notes},
            {"name": "Cello", "channel": 1, "notes": bas_notes},
        ],
        ppq=PPQ,
        tempo_bpm=84.0,
        time_sig=(4, 4),
        tempo_changes=tempo_changes,
    )
    write_reaper_tempo_rpp(rpp_path, tempo_changes, ppq=PPQ)

    # Doğrulama: SMF'den geri oku ve monotonluğu denetle
    mf = read_midi(midi_path)
    read_tempos = [(t, 60_000_000.0 / us) for t, us in sorted(mf.tempos)]
    accel_bpms = [b for t, b in read_tempos if 4 * bar_ticks <= t <= 8 * bar_ticks]
    rit_bpms = [b for t, b in read_tempos if 12 * bar_ticks <= t <= 16 * bar_ticks]
    ok_accel = len(accel_bpms) >= 8 and all(a_ <= b_ for a_, b_ in zip(accel_bpms, accel_bpms[1:])) and accel_bpms[-1] > accel_bpms[0] + 20.0
    ok_rit = len(rit_bpms) >= 8 and all(a_ >= b_ for a_, b_ in zip(rit_bpms, rit_bpms[1:])) and rit_bpms[0] > rit_bpms[-1] + 25.0

    lint_r = subprocess.run(
        [sys.executable, str(KB / "tools" / "lint_midi.py"), str(midi_path), "--key", "C minor"],
        capture_output=True, text=True,
    )
    mv_path = OUT_DIR / f"rule_31_seed{a.seed}_midi_view.txt"
    subprocess.run([sys.executable, str(KB / "tools" / "midi_view.py"), str(midi_path), "--out", str(mv_path)], capture_output=True, text=True)

    passed = bool(ok_accel and ok_rit and lint_r.returncode == 0)
    rep = {
        "rule": 31, "seed": a.seed, "midi_path": str(midi_path), "rpp_path": str(rpp_path),
        "n_tempo_events": len(read_tempos),
        "accel_range_bpm": [round(accel_bpms[0], 2), round(accel_bpms[-1], 2)],
        "ritard_range_bpm": [round(rit_bpms[0], 2), round(rit_bpms[-1], 2)],
        "monotone_accel": ok_accel, "monotone_ritard": ok_rit,
        "lint_rc": lint_r.returncode, "pass": passed, "reliability": "ölçüldü",
    }
    (OUT_DIR / f"rule_31_seed{a.seed}_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Kural 31 (seed={a.seed}) tempo_events={len(read_tempos)} | "
        f"accel={accel_bpms[0]:.1f}->{accel_bpms[-1]:.1f} BPM | "
        f"rit={rit_bpms[0]:.1f}->{rit_bpms[-1]:.1f} BPM | {'PASS' if passed else 'FAIL'}"
    )
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

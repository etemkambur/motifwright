#!/usr/bin/env python3
"""Kural 40 Reçetesi (Faz 3.6): Hafızada İz Bırakan Çözülme Kapanışı (Lingering Afterimage).

Önkoşul:
  Motif DNA kaydı (`motifs/m01_arch_minor.json`) zorunludur.
  Yalnızca lineer sürümde uygulanır (`loop_modu: uygun_degil`).

Yapı (24 ölçü, C minör, 4/4):
  - Ölçü 1-8  (A): Ana motif `m01_arch_minor` piyano + bas + yaylı eşliği (92 BPM)
  - Ölçü 9-16 (B): Doruk — oktav üstte motif + dolgun yaylı + bas (92 BPM)
  - Ölçü 17-24 (Coda — Kural 40): YALNIZCA solo piyano (diğer tüm izler sessiz),
    `augmentation(2.0x)` ile genişletilmiş ana motif DNA'sı (aralık profili benzerliği = 1.00 >= 0.80),
    S-eğrisi final ritardando (%22 tempo düşüşü: 92 -> 72 BPM) ve eriyen velocity (64 -> 26).

Kullanım:
  python recipes/rule_40.py --seed 1
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB = HERE.parent
OUT_DIR = HERE / "out"
sys.path.insert(0, str(KB / "tools"))

import motif_ops  # noqa: E402
from midiio import read_midi, write_midi  # noqa: E402

PPQ = 480


def cosine_sim(a: list[int], b: list[int]) -> float:
    n = min(len(a), len(b))
    if n == 0:
        return 0.0
    va, vb = a[:n], b[:n]
    dot = sum(x * y for x, y in zip(va, vb))
    na = math.sqrt(sum(x * x for x in va))
    nb = math.sqrt(sum(y * y for y in vb))
    return dot / (na * nb + 1e-12)


def s_curve(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 3.0 * u * u - 2.0 * u * u * u


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--motif", default=str(KB / "motifs" / "m01_arch_minor.json"))
    a = ap.parse_args()
    rng = random.Random(a.seed)

    motif_path = Path(a.motif)
    motif = json.loads(motif_path.read_text(encoding="utf-8"))
    errs = motif_ops.validate_motif(motif)
    if errs:
        print("HATA: geçersiz motif DNA:", errs, file=sys.stderr)
        return 1

    bar_ticks = PPQ * 4
    piano_notes: list[tuple[int, int, int, int]] = []
    bas_notes: list[tuple[int, int, int, int]] = []
    str_notes: list[tuple[int, int, int, int]] = []

    chords = [(36, [60, 63, 67]), (44, [60, 63, 68]), (41, [60, 65, 68]), (43, [59, 62, 67])]

    # Ölçü 1-16: Tam kadro (A + B doruk)
    for bar in range(16):
        t0 = bar * bar_ticks
        is_peak = bar >= 8
        root, voicing = chords[bar % 4]
        bas_notes.append((t0, int(bar_ticks * 0.92), root, (92 if is_peak else 74) + rng.randint(-3, 3)))
        for p in voicing:
            str_notes.append((t0, int(bar_ticks * 0.90), p + (12 if is_peak else 0), (84 if is_peak else 62) + rng.randint(-3, 3)))
        # Her 2 ölçüde bir ana motif
        if bar % 2 == 0:
            start_p = 72 if is_peak else 60
            m_notes = motif_ops.to_midi_notes(motif, start_pitch=start_p, start_tick=t0, ppq=PPQ, key="C minor", base_velocity=96 if is_peak else 80)
            piano_notes.extend(m_notes)

    # Ölçü 17-24 (8 ölçü): Kural 40 — YALNIZCA solo piyano, augmented ana motif, %22 ritardando
    aug_motif = motif_ops.augmentation(motif, factor=2.0)
    coda_start = 16 * bar_ticks
    coda_pass1 = motif_ops.to_midi_notes(aug_motif, start_pitch=60, start_tick=coda_start, ppq=PPQ, key="C minor", base_velocity=58, gate=0.94)
    # 2. yineleme (ölçü 19-20): daha sessiz yankı; ölçü 21-24: fragman + uzun tonik/5'li çözülme nefesi
    frag_motif = motif_ops.augmentation(motif_ops.fragmentation(motif, start_idx=0, length=3), factor=2.0)
    coda_pass2 = motif_ops.to_midi_notes(frag_motif, start_pitch=60, start_tick=18 * bar_ticks, ppq=PPQ, key="C minor", base_velocity=42, gate=0.95)
    # Son 4 ölçü (21-24): kırılgan son yankı (E♭4 -> D4 -> C4 uzun sönüm)
    tail_notes = [
        (20 * bar_ticks, PPQ * 4, 63, 36),
        (21 * bar_ticks, PPQ * 4, 62, 32),
        (22 * bar_ticks, PPQ * 7, 60, 26),
    ]
    piano_notes.extend(coda_pass1)
    piano_notes.extend(coda_pass2)
    piano_notes.extend(tail_notes)

    # Tempo haritası: ölçü 1-16 sabit 92 BPM, ölçü 17-24 S-eğrisi %22 düşüş (92 -> 72 BPM)
    tempo_changes = [(0, 92.0)]
    for i in range(17):
        u = i / 16.0
        t = int(round(coda_start + u * (8 * bar_ticks)))
        bpm = round(92.0 + (72.0 - 92.0) * s_curve(u), 2)
        tempo_changes.append((t, bpm))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_40_seed{a.seed}.mid"
    write_midi(
        midi_path,
        [
            {"name": "Piano", "channel": 0, "notes": piano_notes},
            {"name": "Sub Bass", "channel": 1, "notes": bas_notes},
            {"name": "Strings", "channel": 2, "notes": str_notes},
        ],
        ppq=PPQ,
        tempo_bpm=92.0,
        time_sig=(4, 4),
        tempo_changes=tempo_changes,
    )

    # Doğrulama: Son 8 ölçüde (tick >= 16*bar_ticks) aktif iz sayısı == 1 (solo),
    # aralık profili benzerliği >= 0.80, tempo düşüşü %15-%30
    mf = read_midi(midi_path)
    coda_notes = [n for n in mf.notes if n.start >= coda_start]
    coda_tracks = {mf.track_names[n.track] for n in coda_notes}
    coda_pitches = [n.pitch for n in sorted(coda_notes, key=lambda x: x.start)[:len(motif["ritim_iskeleti"])]]
    coda_intervals = [b_ - a_ for a_, b_ in zip(coda_pitches, coda_pitches[1:])]
    orig_intervals = motif["aralik_profili"][: len(motif["ritim_iskeleti"]) - 1]
    sim = cosine_sim(orig_intervals, coda_intervals)
    tempos_bpm = [60_000_000.0 / us for _t, us in sorted(mf.tempos)]
    drop_pct = 100.0 * (tempos_bpm[0] - tempos_bpm[-1]) / tempos_bpm[0]

    lint_r = subprocess.run(
        [sys.executable, str(KB / "tools" / "lint_midi.py"), str(midi_path), "--key", "C minor"],
        capture_output=True, text=True,
    )
    mv_path = OUT_DIR / f"rule_40_seed{a.seed}_midi_view.txt"
    subprocess.run([sys.executable, str(KB / "tools" / "midi_view.py"), str(midi_path), "--out", str(mv_path)], capture_output=True, text=True)

    passed = bool(len(coda_tracks) == 1 and sim >= 0.80 and 15.0 <= drop_pct <= 30.0 and lint_r.returncode == 0)
    rep = {
        "rule": 40, "seed": a.seed, "motif_id": motif["id"], "midi_path": str(midi_path),
        "coda_active_tracks": sorted(coda_tracks), "orig_intervals": orig_intervals,
        "coda_intervals": coda_intervals, "interval_profile_similarity": round(sim, 4),
        "tempo_drop_pct": round(drop_pct, 2), "lint_rc": lint_r.returncode,
        "pass": passed, "reliability": "ölçüldü",
    }
    (OUT_DIR / f"rule_40_seed{a.seed}_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Kural 40 (seed={a.seed}) coda_tracks={sorted(coda_tracks)} | "
        f"motif_sim={sim:.3f} (hedef >=0.80) | tempo_drop=-{drop_pct:.1f}% | {'PASS' if passed else 'FAIL'}"
    )
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

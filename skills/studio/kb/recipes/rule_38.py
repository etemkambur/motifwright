#!/usr/bin/env python3
"""Kural 38 Reçetesi (Pilot — Faz 0.10): Mid/Side EQ Frekans Temizliği.

Amaç:
  140 Hz altı tam mono kilidi, yan (Side) kanalda 200 Hz altı yüksek geçiren (HPF) temizliği;
  orta (Mid) kanal korunur.

Parametreler:
  - side_hpf_hz: 180.0 Hz (140-200 Hz bandında; 4. derece sıfır-faz Butterworth / 24 dB/okt eşdeğeri) [ölçüldü: çevrimdışı + REAPER test]
  - mono_kilit_hz: 140.0 Hz (ölçüm bandı) [teorik/ölçüldü]
  - kabul_testi: low140_side_to_mid_db <= -20.0 dB ve mono_fold_loss_db >= -1.5 dB

Kullanım:
  python recipes/rule_38.py --seed 1
  python recipes/rule_38.py --seed 1 --in-wav input.wav --out-wav output.wav
  python recipes/rule_38.py --seed 1 --write-rpp   # REAPER M/S test RPP üretir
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
TOOLS = KB / "tools"
OUT_DIR = HERE / "out"
sys.path.insert(0, str(TOOLS))

import measure  # noqa: E402
from midiio import write_midi  # noqa: E402

SR = 48000


def apply_ms_low_clean(x: np.ndarray, sr: int, side_hpf_hz: float = 180.0, order: int = 4) -> np.ndarray:
    """Sıfır-faz (linear-phase eşdeğeri) Mid/Side yan kanal yüksek geçiren temizliği.

    Mid = (L + R) / 2   (dokunulmaz — faz ve bas ağırlığı korunur)
    Side = (L - R) / 2  (side_hpf_hz altı sosfiltfilt ile temizlenir; faz kayması = 0)
    L' = Mid + Side',  R' = Mid - Side'
    """
    L, R = x[:, 0].astype(np.float64), x[:, 1].astype(np.float64)
    mid = 0.5 * (L + R)
    side = 0.5 * (L - R)
    # 2. derece sosfiltfilt ileri+geri geçiş = 4. derece (24 dB/okt) sıfır-faz; order=4 -> 8. derece (48 dB/okt)
    sos = signal.butter(order, side_hpf_hz, btype="highpass", fs=sr, output="sos")
    side_clean = signal.sosfiltfilt(sos, side)
    out = np.stack([mid + side_clean, mid - side_clean], axis=1)
    return out


def generate_test_signal(seed: int, duration_s: float = 8.0, sr: int = SR) -> np.ndarray:
    """Deterministik stereo test sinyali:
    - 65 Hz sub + 110 Hz bas (bilinçli stereo faz farkı / genişlik hatası ile <140 Hz yan enerji üretir)
    - 330 Hz + 523 Hz + 1200 Hz stereo geniş pad/melodi (200 Hz üstü stereo alan korunmalı)
    """
    rng = random.Random(seed)
    t = np.arange(int(duration_s * sr)) / sr
    # Düşük frekanslı faz kaymış stereo bas (kural ihlali kaynağı)
    ph_low = rng.uniform(0.7, 1.3)
    sub_L = 0.24 * np.sin(2 * np.pi * 65.41 * t) + 0.16 * np.sin(2 * np.pi * 110.0 * t)
    sub_R = 0.24 * np.sin(2 * np.pi * 65.41 * t + ph_low) + 0.16 * np.sin(2 * np.pi * 110.0 * t - 0.9)
    # Üst/orta bant stereo içerik (korunacak genişlik)
    mid_L = 0.12 * np.sin(2 * np.pi * 329.63 * t) + 0.08 * np.sin(2 * np.pi * 659.25 * t)
    mid_R = 0.12 * np.sin(2 * np.pi * 329.63 * t + 0.5) + 0.08 * np.sin(2 * np.pi * 783.99 * t)
    # Yumuşak fade-in/out
    env = np.ones_like(t)
    fade = int(0.05 * sr)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)
    L = (sub_L + mid_L) * env
    R = (sub_R + mid_R) * env
    x = np.stack([L, R], axis=1)
    peak = np.max(np.abs(x)) + 1e-12
    # -3 dBFS tepeye ölçekle (headroom güvenli)
    return x * (10 ** (-3.0 / 20.0) / peak)


def write_wav_16(path: Path, x: np.ndarray, sr: int = SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = np.max(np.abs(x))
    if peak > 0.891:  # -1.0 dBFS güvenlik sınırı
        x = x * (0.891 / peak)
    wavfile.write(str(path), sr, (np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16))


def write_demo_midi(path: Path, seed: int) -> None:
    """Kural 38 pilotu için lint_midi uyumlu kısa demo MIDI (Sub Bass + Analog Pad)."""
    rng = random.Random(seed)
    ppq = 480
    sub_notes = []
    pad_notes = []
    chords = [(36, [60, 63, 67]), (32, [60, 63, 68]), (34, [62, 65, 70]), (36, [60, 63, 67])]
    for bar, (bass_p, pad_ps) in enumerate(chords):
        t0 = bar * ppq * 4
        sub_notes.append((t0, ppq * 4 - 40, bass_p, 82 + rng.randint(-6, 6)))
        for vi, p in enumerate(pad_ps):
            pad_notes.append((t0, ppq * 4 - 60, p, 66 + vi * 3 + rng.randint(-5, 5)))
    write_midi(
        path,
        [
            {"name": "Sub Bass", "channel": 0, "notes": sub_notes},
            {"name": "Analog Pad", "channel": 1, "notes": pad_notes},
        ],
        ppq=ppq,
        tempo_bpm=92.0,
        time_sig=(4, 4),
    )


def write_reaper_ms_rpp(rpp_path: Path, in_wav: Path, out_wav: Path, side_hpf_hz: float = 180.0, duration_s: float = 8.0) -> None:
    """REAPER 7.86 Mid/Side zinciri: JS: KanakaMSEncoder1 -> ReaEQ (yalnızca ch2=Side 2x HPF) -> JS: KanakaMS5."""
    import build_base_rpp  # noqa: E402

    reaeq_side = build_base_rpp.build_reaeq_vst(
        [(4, 1, side_hpf_hz, 1.0, 1.414), (4, 1, side_hpf_hz, 1.0, 1.414)],
        in_pins=(0, 2),
        out_pins=(0, 2),
        indent="    ",
    )
    rpp = f'''<REAPER_PROJECT 0.1 "7.86/win64" 1732510000
  RENDER_FILE "{out_wav}"
  RENDER_PATTERN ""
  RENDER_FMT 0 2 {SR}
  RENDER_1X 0
  RENDER_RANGE 0 0 {duration_s:.4f} 18 1000
  RENDER_RESAMPLE 3 0 1
  RENDER_ADDTOPROJ 0
  RENDER_STEMS 0
  RENDER_DITHER 0
  SAMPLERATE {SR} 0 0
  <RENDER_CFG
    ZXZhdwAQAAAA
  >
  TEMPO 92 4 4
  MASTER_NCH 2 2
  MASTER_VOLUME 1 0 -1 -1 1
  MASTER_FX 1
  <MASTERFXLIST
    SHOW 0
    BYPASS 0 0 0
    <JS utility/KanakaMSEncoder1 ""
      - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    >
    WAK 0 0
{reaeq_side}
    WAK 0 0
    <JS utility/KanakaMS5 ""
      0 0 0 - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    >
    WAK 0 0
  >
  <TRACK
    NAME "Rule38_TestInput"
    VOLPAN 1 0 -1 -1 1
    NCHAN 2
    <ITEM
      POSITION 0.0
      LENGTH {duration_s:.4f}
      LOOP 0
      NAME "Rule38_Before"
      <SOURCE WAVE
        FILE "{in_wav}"
      >
    >
  >
>
'''
    rpp_path.parent.mkdir(parents=True, exist_ok=True)
    rpp_path.write_text(rpp, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--side-hpf", type=float, default=180.0, help="Yan kanal HPF kesim frekansı (Hz, 140-200 arası)")
    ap.add_argument("--in-wav", help="Mevcut bir WAV üzerinde uygula (verilmezse deterministik test sinyali üretilir)")
    ap.add_argument("--out-wav", help="İşlenmiş WAV çıktı yolu")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    midi_path = OUT_DIR / f"rule_38_seed{args.seed}.mid"
    write_demo_midi(midi_path, args.seed)

    if args.in_wav:
        before_path = Path(args.in_wav)
        sr, x_before = measure.load_wav(before_path)
    else:
        sr = SR
        x_before = generate_test_signal(args.seed, duration_s=8.0, sr=sr)
        before_path = OUT_DIR / f"rule_38_seed{args.seed}_before.wav"
        write_wav_16(before_path, x_before, sr)

    x_after = apply_ms_low_clean(x_before, sr, side_hpf_hz=args.side_hpf, order=4)
    after_path = Path(args.out_wav) if args.out_wav else (OUT_DIR / f"rule_38_seed{args.seed}_after.wav")
    write_wav_16(after_path, x_after, sr)

    m_before = measure.analyze(before_path)
    m_after = measure.analyze(after_path)

    print(f"Kural 38 Pilot (seed={args.seed}, side_hpf={args.side_hpf} Hz)")
    print(f"  MIDI   : {midi_path}")
    print(f"  ÖNCE   : low140_side_to_mid_db = {m_before['low140_side_to_mid_db']:+7.2f} dB | "
          f"mono_fold_loss_db = {m_before['mono_fold_loss_db']:+6.2f} dB | "
          f"corr = {m_before['stereo_correlation']:+.3f} | TP = {m_before['true_peak_dbtp']:+.2f} dBTP")
    print(f"  SONRA  : low140_side_to_mid_db = {m_after['low140_side_to_mid_db']:+7.2f} dB | "
          f"mono_fold_loss_db = {m_after['mono_fold_loss_db']:+6.2f} dB | "
          f"corr = {m_after['stereo_correlation']:+.3f} | TP = {m_after['true_peak_dbtp']:+.2f} dBTP")

    ok_side = m_after["low140_side_to_mid_db"] <= -20.0
    ok_mono = m_after["mono_fold_loss_db"] >= -1.5
    ok_tp = m_after["true_peak_dbtp"] <= -1.0
    report = {
        "rule": 38,
        "seed": args.seed,
        "side_hpf_hz": args.side_hpf,
        "before": m_before,
        "after": m_after,
        "pass": bool(ok_side and ok_mono and ok_tp),
        "reliability": "ölçüldü",
    }
    rep_path = OUT_DIR / f"rule_38_seed{args.seed}_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  SONUÇ  : {'PASS' if report['pass'] else 'FAIL'}  (rapor: {rep_path})")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())

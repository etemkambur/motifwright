#!/usr/bin/env python3
"""Oyun ses döngüsü (seamless loop) aracı — Faz 2.17.

Özellikler:
  - Reverb/delay kuyruğunu loop uzunluğundan (L) kesip başlangıca overlap-add ile sarar (wrap-around / folded tail).
  - DC ofset temizliği ve dikişte kısa raised-cosine çapraz geçiş (varsayılan 3 ms) uygular.
  - Dikiş noktasında (son örnek -> ilk örnek) genlik sıçraması (tık/click), türev sürekliliği,
    RMS enerji sürekliliği ve sınır pencere korelasyonunu ölçer.
  - İsteğe bağlı True Peak headroom tavanı (varsayılan -1.5 dBTP — Ogg Vorbis taşma güvenliği).
  - `--ogg` ile `measure.py` üzerinden gerçek Ogg Vorbis encode sonrası True Peak denetimi yapar.

Kullanım:
  python tools/make_loop.py input_with_tail.wav --loop-sec 8.0 --out loop.wav --ogg
  python tools/make_loop.py input_with_tail.wav --bpm 120 --bars 4 --out loop.wav --ogg --json report.json
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import measure  # noqa: E402


def write_wav_16(path: Path, x: np.ndarray, sr: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(path), sr, (np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16))


def wrap_reverb_tail(
    x: np.ndarray,
    sr: int,
    loop_samples: int,
    crossfade_ms: float = 3.0,
    target_tp_db: float | None = -1.5,
) -> np.ndarray:
    """Reverb kuyruğunu başa overlap-add ile sarar ve dikişte tık önleyici mikro çapraz geçiş uygular."""
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    x = x[:, :2].astype(np.float64)
    if loop_samples <= 0 or loop_samples > len(x):
        raise ValueError(f"loop_samples ({loop_samples}) giriş uzunluğu (1..{len(x)}) dışında")

    # DC ofset temizliği
    x = x - np.mean(x, axis=0, keepdims=True)

    body = x[:loop_samples].copy()
    tail = x[loop_samples:]

    # Kuyruğu başa overlap-add ile sar (kuyruk loop'tan uzunsa döngüsel katla)
    if len(tail) > 0:
        pos = 0
        while pos < len(tail):
            chunk = tail[pos : pos + loop_samples]
            body[: len(chunk)] += chunk
            pos += len(chunk)

    # Dikiş (son örnek -> ilk örnek) tık önleyici kısa raised-cosine düzeltme
    xf = int(round(crossfade_ms / 1000.0 * sr))
    xf = min(xf, loop_samples // 8)
    if xf >= 2:
        # Son xf örnekten başlangıçta 0'a yakın süreklilik için dairesel harmanlama:
        # Dikişteki anlık farkı son xf örnek boyunca yumuşakça sönümle (genlik atlamasını sıfırlar)
        jump = body[0] - body[-1]  # shape (2,)
        w = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, xf)))[:, None]
        body[-xf:] += jump[None, :] * w

    # İsteğe bağlı True Peak güvenlik tavanı (OGG encode sonrası <= -1.0 dBTP için -1.5 dBTP önerilir)
    if target_tp_db is not None:
        cur_tp = measure.true_peak_db(body)
        if cur_tp > target_tp_db:
            body = body * (10.0 ** ((target_tp_db - cur_tp) / 20.0))

    return body


def check_seam(y: np.ndarray, sr: int, win_ms: float = 25.0) -> dict:
    """Dikiş noktasında (son -> baş) tık (click), türev sürekliliği, RMS farkı ve korelasyon kontrolü."""
    if y.ndim == 1:
        y = np.stack([y, y], axis=1)
    y = y[:, :2].astype(np.float64)
    rms_all = float(np.sqrt(np.mean(y ** 2)) + 1e-12)
    step = float(np.max(np.abs(y[0] - y[-1])))
    step_db = float(20.0 * np.log10(max(step, 1e-12)))
    step_to_rms = float(step / rms_all)

    # 1. türev sürekliliği: dikiş öncesi/sonrası eğim farkı vs normal örnek-arası adım
    typical_diff = float(np.percentile(np.abs(np.diff(y, axis=0)), 95) + 1e-12)
    seam_slope_jump = float(np.max(np.abs((y[0] - y[-1]) - 0.5 * ((y[-1] - y[-2]) + (y[1] - y[0])))))
    slope_ratio = float(seam_slope_jump / typical_diff)

    # Dikiş çevresindeki enerji sürekliliği (son win_ms vs ilk win_ms)
    w = max(16, min(int(round(win_ms / 1000.0 * sr)), len(y) // 4))
    tail_end = y[-w:]
    head_start = y[:w]
    rms_end = float(np.sqrt(np.mean(tail_end ** 2)) + 1e-12)
    rms_start = float(np.sqrt(np.mean(head_start ** 2)) + 1e-12)
    rms_diff_db = float(20.0 * np.log10(rms_start / rms_end))

    # Dikiş stereo korelasyonu (ilk ve son pencerede faz tutarlılığı)
    corr_head = float(np.corrcoef(head_start[:, 0], head_start[:, 1])[0, 1]) if np.std(head_start[:, 0]) > 1e-9 and np.std(head_start[:, 1]) > 1e-9 else 1.0
    corr_tail = float(np.corrcoef(tail_end[:, 0], tail_end[:, 1])[0, 1]) if np.std(tail_end[:, 0]) > 1e-9 and np.std(tail_end[:, 1]) > 1e-9 else 1.0

    # Tık yok ölçütü: dikiş adımı <= -30 dBFS VEYA (RMS'e göre küçük ve eğim sıçraması < 2.5x)
    click_free = bool((step_db <= -30.0 or step_to_rms <= 0.12) and slope_ratio <= 2.5)
    return {
        "seam_step_abs": round(step, 6),
        "seam_step_db": round(step_db, 2),
        "seam_step_to_rms": round(step_to_rms, 4),
        "seam_slope_ratio": round(slope_ratio, 3),
        "seam_rms_diff_db": round(rms_diff_db, 2),
        "seam_corr_head": round(corr_head, 3),
        "seam_corr_tail": round(corr_tail, 3),
        "click_free": click_free,
        "reliability": "ölçüldü",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input_wav", help="Kuyruklu giriş WAV dosyası (süre >= loop süresi)")
    ap.add_argument("--loop-sec", type=float, help="Hedef loop süresi (saniye)")
    ap.add_argument("--bpm", type=float, help="--bars ile birlikte loop süresini BPM'den hesaplar")
    ap.add_argument("--bars", type=int, help="Loop ölçü sayısı (--bpm gerekir)")
    ap.add_argument("--beats-per-bar", type=int, default=4)
    ap.add_argument("--crossfade-ms", type=float, default=3.0)
    ap.add_argument("--target-tp", type=float, default=-1.5, help="WAV True Peak tavanı dBTP (OGG güvenliği için -1.5)")
    ap.add_argument("--out", required=True, help="Çıktı dikişsiz loop WAV yolu")
    ap.add_argument("--ogg", action="store_true", help="Ogg Vorbis encode sonrası True Peak kontrolü yap")
    ap.add_argument("--json", help="Ölçüm ve dikiş raporunu JSON olarak kaydet")
    args = ap.parse_args()

    sr, x = measure.load_wav(args.input_wav)
    if args.loop_sec is not None:
        loop_sec = args.loop_sec
    elif args.bpm and args.bars:
        loop_sec = (60.0 / args.bpm) * args.beats_per_bar * args.bars
    else:
        ap.error("--loop-sec VEYA (--bpm ve --bars) gerekli")

    loop_samples = int(round(loop_sec * sr))
    y = wrap_reverb_tail(x, sr, loop_samples, crossfade_ms=args.crossfade_ms, target_tp_db=args.target_tp)
    out_path = Path(args.out)
    write_wav_16(out_path, y, sr)

    seam = check_seam(y, sr)
    metrics = measure.analyze(out_path, bpm=args.bpm, beats_per_bar=args.beats_per_bar)
    ogg_res = measure.ogg_true_peak(out_path) if args.ogg else None

    ogg_ok = True
    if ogg_res and "true_peak_dbtp" in ogg_res:
        ogg_ok = ogg_res["true_peak_dbtp"] <= -1.0

    passed = bool(seam["click_free"] and metrics["true_peak_dbtp"] <= -1.0 and ogg_ok)
    report = {
        "input": str(args.input_wav),
        "output": str(out_path),
        "loop_sec": round(loop_samples / sr, 4),
        "tail_wrapped_sec": round(max(0, len(x) - loop_samples) / sr, 4),
        "crossfade_ms": args.crossfade_ms,
        "seam": seam,
        "metrics": metrics,
        "ogg_encode": ogg_res,
        "pass": passed,
        "reliability": "ölçüldü",
    }
    if args.json:
        Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"make_loop: {out_path.name} ({report['loop_sec']} s, sarılan kuyruk={report['tail_wrapped_sec']} s)")
    print(f"  Dikiş : step={seam['seam_step_db']} dBFS (ratio={seam['seam_step_to_rms']}), "
          f"slope_ratio={seam['seam_slope_ratio']}, rms_diff={seam['seam_rms_diff_db']} dB, click_free={seam['click_free']}")
    print(f"  WAV   : TP={metrics['true_peak_dbtp']} dBTP, LUFS={metrics['integrated_lufs']}, mono_fold={metrics['mono_fold_loss_db']} dB")
    if ogg_res:
        print(f"  OGG   : {ogg_res}")
    print(f"  SONUÇ : {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Render ölçüm aracı: ITU-R BS.1770 LUFS, EBU R128 LRA, 4x true peak, stereo/mono disiplini,
bant dağılımı, bölüm (ölçü) bazlı enerji eğrisi. Yalnızca numpy + scipy gerekir.

Kullanım:
  python measure.py render.wav                       # master hedefleriyle karşılaştır
  python measure.py piano_stem.wav --bus piano_bus   # bus bazlı hedefler
  python measure.py render.wav --bpm 92 --ogg        # ölçü başı enerji + OGG sonrası true peak
  python measure.py --baseline reference_wavs/ --out baseline.json   # 11 parçadan referans aralığı

Not: Ölçülen her sayı 'ölçüldü' güvenilirlik etiketine sahiptir; eşikler TARGETS.json'dan gelir.
Eşik null ise sonuç NO_TARGET basılır (başarısız sayılmaz).
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
DEFAULT_TARGETS = HERE.parent / "TARGETS.json"


# ---------------------------------------------------------------- I/O
def load_wav(path):
    sr, data = wavfile.read(str(path))
    if data.dtype == np.int16:
        x = data.astype(np.float64) / 32768.0
    elif data.dtype == np.int32:
        x = data.astype(np.float64) / 2147483648.0
    elif data.dtype == np.uint8:
        x = (data.astype(np.float64) - 128.0) / 128.0
    else:
        x = data.astype(np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    return sr, x[:, :2]


# ---------------------------------------------------------------- BS.1770
def _k_weight(x, sr):
    # Aşama 1: yüksek raf (head-effect)
    G, Q, fc = 3.999843853973347, 0.7071752369554196, 1681.9744509555319
    K = np.tan(np.pi * fc / sr)
    Vh = 10 ** (G / 20)
    Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    b = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
    a = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    y = signal.lfilter(b, a, x, axis=0)
    # Aşama 2: RLB yüksek geçiren
    fc2, Q2 = 38.13547087602444, 0.5003270373238773
    K = np.tan(np.pi * fc2 / sr)
    a0 = 1 + K / Q2 + K * K
    a = [1, 2 * (K * K - 1) / a0, (1 - K / Q2 + K * K) / a0]
    return signal.lfilter([1, -2, 1], a, y, axis=0)


def _block_power(y, sr, win_s, step_s):
    win, step = int(round(win_s * sr)), int(round(step_s * sr))
    if len(y) < win:
        return np.empty((0, y.shape[1]))
    sq = np.cumsum(np.vstack([np.zeros((1, y.shape[1])), y * y]), axis=0)
    starts = np.arange(0, len(y) - win + 1, step)
    return (sq[starts + win] - sq[starts]) / win           # (blok, kanal)


def loudness(x, sr):
    y = _k_weight(x, sr)
    z = _block_power(y, sr, 0.4, 0.1).sum(axis=1)           # kanal ağırlıkları L=R=1
    if len(z) == 0:
        return None, None
    lk = -0.691 + 10 * np.log10(np.maximum(z, 1e-12))
    z1 = z[lk > -70]
    if len(z1) == 0:
        return -70.0, 0.0
    rel = -0.691 + 10 * np.log10(z1.mean()) - 10
    z2 = z1[(-0.691 + 10 * np.log10(z1)) > rel]
    integrated = -0.691 + 10 * np.log10(z2.mean())
    # LRA (EBU Tech 3342): 3 s pencere, 1 s adım, -70 mutlak, -20 LU göreli kapı, p95 - p10
    zs = _block_power(y, sr, 3.0, 1.0).sum(axis=1)
    lra = 0.0
    if len(zs) >= 2:
        ls = -0.691 + 10 * np.log10(np.maximum(zs, 1e-12))
        zs1 = zs[ls > -70]
        if len(zs1):
            rel2 = -0.691 + 10 * np.log10(zs1.mean()) - 20
            sel = (-0.691 + 10 * np.log10(zs1))
            sel = sel[sel > rel2]
            if len(sel) >= 2:
                lra = float(np.percentile(sel, 95) - np.percentile(sel, 10))
    return float(integrated), lra


def true_peak_db(x):
    peak = 0.0
    for ch in range(x.shape[1]):
        up = signal.resample_poly(x[:, ch], 4, 1)
        peak = max(peak, float(np.max(np.abs(up))))
    return 20 * np.log10(max(peak, 1e-12))


# ---------------------------------------------------------------- spektral / stereo
def band_percentages(mid, sr):
    f, p = signal.welch(mid, fs=sr, nperseg=8192)
    tot = p.sum() + 1e-20
    edges = [(0, 60), (60, 250), (250, 1000), (1000, 4000), (4000, 10000), (10000, sr / 2)]
    names = ["sub_<60", "low_60-250", "lowmid_250-1k", "mid_1k-4k", "high_4k-10k", "air_>10k"]
    return {n: float(100 * p[(f >= lo) & (f < hi)].sum() / tot) for n, (lo, hi) in zip(names, edges)}


def lowband_side_to_mid_db(L, R, sr, cutoff=140.0):
    sos = signal.butter(4, cutoff, btype="low", fs=sr, output="sos")
    m = signal.sosfiltfilt(sos, (L + R) / 2)
    s = signal.sosfiltfilt(sos, (L - R) / 2)
    return 10 * np.log10((np.mean(s ** 2) + 1e-20) / (np.mean(m ** 2) + 1e-20))


def silence_and_tail_metrics(x, sr, win_s=0.1, hop_s=0.05):
    """Giriş sessizliği (<=3.0 sn), kapanış kuyruğu (son notadan -60 dBFS'e <=3.0-3.5 sn)
    ve parça içi yapay sessizlik dedektörü:
      - v2 legacy: < -50 dBFS ve >= 0.4 sn (mid_track_silence_count)
      - v4 sert eşik: < -68 dBFS ve >= 3.0 sn (mid_track_silence_v4_count; doğal 1-2 sn piyano/nefes boşlukları serbest)
    """
    win = max(1, int(round(win_s * sr)))
    hop = max(1, int(round(hop_s * sr)))
    dur_s = len(x) / sr
    if len(x) < win:
        return {
            "intro_silence_s": round(dur_s, 2),
            "outro_tail_s": 0.0,
            "mid_track_silence_count": 0,
            "mid_track_silence_max_s": 0.0,
            "mid_track_silence_v4_count": 0,
            "mid_track_silence_v4_max_s": 0.0,
        }
    power = np.mean(x * x, axis=1)
    cs = np.concatenate(([0.0], np.cumsum(power)))
    starts = np.arange(0, len(power) - win + 1, hop)
    rms = np.sqrt(np.maximum((cs[starts + win] - cs[starts]) / win, 1e-20))
    db = 20.0 * np.log10(rms)
    times = starts / sr

    active_50 = np.where(db >= -50.0)[0]
    if len(active_50) == 0:
        return {
            "intro_silence_s": round(dur_s, 2),
            "outro_tail_s": 0.0,
            "mid_track_silence_count": 0,
            "mid_track_silence_max_s": 0.0,
            "mid_track_silence_v4_count": 0,
            "mid_track_silence_v4_max_s": 0.0,
        }
    first_idx = int(active_50[0])
    intro_silence_s = float(times[first_idx])

    active_40 = np.where(db >= -40.0)[0]
    last_note_idx = int(active_40[-1]) if len(active_40) else int(active_50[-1])
    last_note_t = float(times[last_note_idx]) + win_s

    after_60 = np.where(db[last_note_idx:] > -60.0)[0]
    if len(after_60):
        tail_end_idx = last_note_idx + int(after_60[-1])
        tail_end_t = float(times[tail_end_idx]) + win_s
    else:
        tail_end_t = last_note_t
    outro_tail_s = max(0.0, tail_end_t - last_note_t)

    def _find_drops(lo_i, hi_i, thresh_db, min_s):
        drops, run = [], 0
        for idx in range(lo_i, hi_i):
            if db[idx] < thresh_db:
                run += 1
            else:
                if run * hop_s >= min_s:
                    drops.append(run * hop_s)
                run = 0
        if run * hop_s >= min_s:
            drops.append(run * hop_s)
        return drops

    margin = int(round(0.5 / hop_s))
    lo_i = min(len(db), first_idx + margin)
    hi_i = max(lo_i, last_note_idx - margin)
    mid_drops = _find_drops(lo_i, hi_i, -50.0, 0.4)
    mid_drops_v4 = _find_drops(lo_i, hi_i, -68.0, 3.0)

    return {
        "intro_silence_s": round(intro_silence_s, 2),
        "outro_tail_s": round(outro_tail_s, 2),
        "mid_track_silence_count": len(mid_drops),
        "mid_track_silence_max_s": round(max(mid_drops), 2) if mid_drops else 0.0,
        "mid_track_silence_v4_count": len(mid_drops_v4),
        "mid_track_silence_v4_max_s": round(max(mid_drops_v4), 2) if mid_drops_v4 else 0.0,
    }


def pad_wall_metrics(pad_wav_path, active_db=-50.0, max_ratio=0.85, win_s=0.2):
    """FM#17 PAD_WALL dedektörü: Atmosphere_Pad stem'inin parça boyunca kesintisiz aktiflik oranını ölçer."""
    sr, x = load_wav(pad_wav_path)
    win = max(1, int(round(win_s * sr)))
    n_frames = len(x) // win
    if n_frames == 0:
        return {"pad_active_ratio": 0.0, "pad_wall_warn": False}
    power = np.mean(x[:n_frames * win] ** 2, axis=1).reshape(n_frames, win).mean(axis=1)
    db = 10.0 * np.log10(np.maximum(power, 1e-20))
    ratio = float(np.mean(db >= active_db))
    return {"pad_active_ratio": round(ratio, 3), "pad_wall_warn": bool(ratio > max_ratio)}


def noise_floor_hf_flatness(mid, sr, win_s=0.1):
    """Sessiz karelerde (< -55 dBFS) 8 kHz üstü spektral düzlük (spectral flatness)."""
    if sr <= 16000:
        return None
    win = max(256, int(round(win_s * sr)))
    n_frames = len(mid) // win
    if n_frames == 0:
        return None
    frames = mid[:n_frames * win].reshape(n_frames, win)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(frames * frames, axis=1)) + 1e-12)
    quiet = frames[rms_db < -55.0]
    if len(quiet) == 0:
        return None
    q = quiet[:40].reshape(-1)
    nperseg = min(2048, len(q))
    if nperseg < 64:
        return None
    f, p = signal.welch(q, fs=sr, nperseg=nperseg)
    hf = p[f >= 8000.0]
    if len(hf) < 4:
        return None
    hf = np.maximum(hf, 1e-24)
    gmean = float(np.exp(np.mean(np.log(hf))))
    amean = float(np.mean(hf))
    return round(gmean / (amean + 1e-24), 4)


def ambient_evolution_metrics(mid, sr):
    """t01-t03 ritimsiz ambient evrim metriği: filtre/centroid hareketi, register genişlemesi ve yoğunluk eğrisi."""
    win = max(2048, int(round(2.0 * sr)))
    n_win = len(mid) // win
    if n_win < 2:
        return {"centroid_range_hz": 0.0, "bandwidth_range_hz": 0.0, "rms_quarter_range_db": 0.0, "evolves": False}
    centroids, bws, rms_dbs = [], [], []
    for i in range(n_win):
        seg = mid[i * win:(i + 1) * win]
        rms_dbs.append(float(20.0 * np.log10(np.sqrt(np.mean(seg * seg)) + 1e-12)))
        f, p = signal.welch(seg, fs=sr, nperseg=min(4096, len(seg)))
        ptot = float(p.sum()) + 1e-20
        c = float((f * p).sum() / ptot)
        bw = float(np.sqrt((((f - c) ** 2) * p).sum() / ptot))
        centroids.append(c)
        bws.append(bw)
    c_range = max(centroids) - min(centroids)
    bw_range = max(bws) - min(bws)
    q_size = max(1, len(rms_dbs) // 4)
    q_means = [float(np.mean(rms_dbs[i:i + q_size])) for i in range(0, len(rms_dbs), q_size)][:4]
    q_range = max(q_means) - min(q_means) if len(q_means) >= 2 else 0.0
    return {
        "centroid_range_hz": round(c_range, 1),
        "bandwidth_range_hz": round(bw_range, 1),
        "rms_quarter_range_db": round(q_range, 2),
        "evolves": bool(c_range >= 40.0 or bw_range >= 60.0 or q_range >= 2.5),
    }


def analyze(path, bpm=None, beats_per_bar=4):
    sr, x = load_wav(path)
    L, R = x[:, 0], x[:, 1]
    mid = (L + R) / 2
    integ, lra = loudness(x, sr)
    rms = float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    peak = float(np.max(np.abs(x)) + 1e-12)
    bands = band_percentages(mid, sr)
    corr = float(np.corrcoef(L, R)[0, 1]) if np.std(L) > 1e-9 and np.std(R) > 1e-9 else 1.0
    fold = 10 * np.log10((np.mean(mid ** 2) + 1e-20) / ((np.mean(L ** 2) + np.mean(R ** 2)) / 2 + 1e-20))
    sil = silence_and_tail_metrics(x, sr)
    hf_flat = noise_floor_hf_flatness(mid, sr)
    amb_evo = ambient_evolution_metrics(mid, sr)
    res = {
        "file": Path(path).name,
        "sample_rate": sr,
        "duration_s": round(len(x) / sr, 2),
        "integrated_lufs": None if integ is None else round(integ, 2),
        "lra_lu": None if lra is None else round(lra, 2),
        "true_peak_dbtp": round(true_peak_db(x), 2),
        "sample_peak_dbfs": round(20 * np.log10(peak), 2),
        "crest_factor_db": round(20 * np.log10(peak / rms), 2),
        "stereo_correlation": round(corr, 3),
        "mono_fold_loss_db": round(float(fold), 2),
        "low140_side_to_mid_db": round(float(lowband_side_to_mid_db(L, R, sr)), 2),
        "hf_above_4k_pct": round(bands["high_4k-10k"] + bands["air_>10k"], 4),
        "band_mid_1k_4k_pct": round(bands["mid_1k-4k"], 3),
        "band_high_4k_10k_pct": round(bands["high_4k-10k"], 3),
        "intro_silence_s": sil["intro_silence_s"],
        "outro_tail_s": sil["outro_tail_s"],
        "mid_track_silence_count": sil["mid_track_silence_count"],
        "mid_track_silence_max_s": sil["mid_track_silence_max_s"],
        "mid_track_silence_v4_count": sil["mid_track_silence_v4_count"],
        "mid_track_silence_v4_max_s": sil["mid_track_silence_v4_max_s"],
        "noise_floor_hf_flatness_gt8k": hf_flat,
        "ambient_evolution": amb_evo,
        "bands_pct": {k: round(v, 3) for k, v in bands.items()},
        "reliability": "ölçüldü",
    }
    if bpm:
        bar = int(round(sr * 60.0 / bpm * beats_per_bar))
        curve = []
        for i in range(0, len(x) - bar + 1, bar):
            seg = x[i:i + bar]
            curve.append(round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1))
        res["energy_per_bar_dbfs"] = curve
        if len(curve) > 3:
            res["energy_curve_range_db"] = round(max(curve) - min(curve), 1)
    return res


# ---------------------------------------------------------------- OGG sonrası
def ogg_true_peak(path, quality=5):
    if shutil.which("ffmpeg"):
        with tempfile.TemporaryDirectory() as td:
            ogg, back = Path(td) / "t.ogg", Path(td) / "t.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-c:a", "libvorbis",
                            "-q:a", str(quality), str(ogg)], check=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ogg), "-c:a", "pcm_f32le",
                            str(back)], check=True)
            sr, x = load_wav(back)
            return {"codec": f"libvorbis q{quality} (ffmpeg)", "true_peak_dbtp": round(true_peak_db(x), 2)}
    try:
        import soundfile as sf  # libsndfile yerleşik OGG/Vorbis desteği
        sr, x = load_wav(path)
        with tempfile.TemporaryDirectory() as td:
            ogg = Path(td) / "t.ogg"
            y = x.astype(np.float32)
            y = y[:, None] if y.ndim == 1 else y
            with sf.SoundFile(str(ogg), "w", sr, y.shape[1], format="OGG", subtype="VORBIS") as fh:
                for i in range(0, len(y), 4096):  # tek seferde yazmak libsndfile'da yığın taşırıyor
                    fh.write(y[i:i + 4096])
            y, _ = sf.read(str(ogg), dtype="float64", always_2d=True)
            return {"codec": "libvorbis (soundfile/libsndfile)", "true_peak_dbtp": round(float(true_peak_db(y[:, :2])), 2)}
    except Exception as exc:
        return {"skipped": f"ffmpeg PATH'te yok ve soundfile OGG başarısız ({exc}); kayıplı encode sonrası true peak ölçülemedi"}


# ---------------------------------------------------------------- hedef karşılaştırma
def check_targets(res, targets_path, section):
    try:
        targets = json.loads(Path(targets_path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [("(TARGETS.json yok)", "NO_TARGET", "")]
    sec = targets.get(section, {})
    out = []
    for metric, spec in sec.items():
        if metric.startswith("_"):
            continue
        lo, hi = spec.get("min"), spec.get("max")
        src_key = spec.get("metric_source", metric)
        val = res.get(src_key)
        if val is None:
            if spec.get("optional"):
                continue
            out.append((metric, "NO_DATA", ""))
            continue
        # v4: noise_floor_hf_flatness_gt8k yalnızca air_>10k > eşik iken uyarır (16-bit taban gürültüsü yalancı alarmını kaldır)
        air_gate = spec.get("only_when_air_gt_pct")
        if air_gate is not None:
            air_pct = (res.get("bands_pct") or {}).get("air_>10k", 0.0)
            if air_pct <= float(air_gate):
                out.append((metric, "PASS", f"değer {val} (air_>10k=%{air_pct:.3f} <= %{air_gate}, yalancı alarm kapalı)"))
                continue
        if lo is None and hi is None:
            out.append((metric, "NO_TARGET", f"değer {val} (eşik baseline sonrası belirlenecek)"))
            continue
        ok = (lo is None or val >= lo) and (hi is None or val <= hi)
        sev = str(spec.get("severity", "fail")).lower()
        rel = spec.get("reliability", "")
        tag = f" [{rel}]" if rel else ""
        if ok:
            status = "PASS"
        elif sev == "warn" or spec.get("heuristic"):
            status = "WARN"
        else:
            status = "FAIL"
        out.append((metric, status, f"değer {val}  hedef [{lo}, {hi}]{tag}"))
    return out


# ---------------------------------------------------------------- baseline
def baseline(folder, out_path):
    rows = [analyze(p) for p in sorted(Path(folder).glob("*.wav"))]
    if not rows:
        raise SystemExit("Klasörde .wav yok")
    keys = ["integrated_lufs", "lra_lu", "true_peak_dbtp", "crest_factor_db", "stereo_correlation",
            "mono_fold_loss_db", "low140_side_to_mid_db", "hf_above_4k_pct"]
    summary = {}
    for k in keys:
        vals = [r[k] for r in rows if r[k] is not None]
        if not vals:
            continue
        q = statistics.quantiles(vals, n=10) if len(vals) >= 3 else [min(vals)] * 9
        summary[k] = {"min": min(vals), "p10": round(q[0], 2), "median": round(statistics.median(vals), 2),
                      "p90": round(q[-1], 2), "max": max(vals), "n": len(vals)}
    result = {"reliability": "ölçüldü", "n_tracks": len(rows), "summary": summary,
              "per_track": rows,
              "note": "p10-p90 aralığını TARGETS.json'a 'önerilen hedef' olarak taşı; insan onayı şart."}
    Path(out_path).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(rows)} parça ölçüldü → {out_path}")
    for k, v in summary.items():
        print(f"  {k:24} p10={v['p10']:>8}  medyan={v['median']:>8}  p90={v['p90']:>8}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wav", nargs="?")
    ap.add_argument("--bus", default="master", help="TARGETS.json bölümü: master | piano_bus | ...")
    ap.add_argument("--targets", default=str(DEFAULT_TARGETS))
    ap.add_argument("--bpm", type=float)
    ap.add_argument("--beats-per-bar", type=int, default=4)
    ap.add_argument("--ogg", action="store_true")
    ap.add_argument("--pad-stem", help="FM#17 PAD_WALL kontrolü için opsiyonel Atmosphere_Pad stem WAV yolu")
    ap.add_argument("--json", help="sonucu JSON dosyasına yaz")
    ap.add_argument("--baseline", help="klasördeki tüm .wav dosyalarından referans aralığı çıkar")
    ap.add_argument("--out", default="baseline.json")
    args = ap.parse_args()

    if args.baseline:
        return baseline(args.baseline, args.out)
    if not args.wav:
        ap.error("wav dosyası ya da --baseline gerekli")

    res = analyze(args.wav, args.bpm, args.beats_per_bar)
    if args.pad_stem:
        res.update(pad_wall_metrics(args.pad_stem))
    if args.ogg:
        res["ogg_encode"] = ogg_true_peak(args.wav)
    verdicts = check_targets(res, args.targets, args.bus)
    res["verdicts"] = [{"metric": m, "result": r, "detail": d} for m, r, d in verdicts]
    for k, v in res.items():
        if k not in ("verdicts", "bands_pct", "energy_per_bar_dbfs"):
            print(f"{k:26} {v}")
    print("bantlar %:", res["bands_pct"])
    print("\nHEDEF KONTROLÜ  (bölüm:", args.bus + ")")
    for m, r, d in verdicts:
        print(f"  {r:9} {m:28} {d}")
    if args.json:
        Path(args.json).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(1 if any(r == "FAIL" for _, r, _ in verdicts) else 0)


if __name__ == "__main__":
    main()

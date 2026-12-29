#!/usr/bin/env python3
"""Lab: tek nota render'larından velocity→dB tablosu ve atak gecikmesi (ms) çıkarır.
Dosya adı deseni:  <enstruman>_v<velocity>.wav   (ör. cello_sustain_v064.wav)
REAPER'dan her velocity için tek notayı render et (Faz 0 reçetesi), bu araç ölçer.
  python lab_analyze_notes.py lab/notes/ --out lab/velocity_table.json [--onset-db -40]
Çıktı her enstrüman için: {velocity: {peak_db, rms_db_ilk_500ms, onset_ms}}  — güvenilirlik: ölçüldü.
Kural 30 (atak telafisi) ve Kural 32 (hayalet/aksan) bu tabloyu kullanır."""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import wavfile


def load_mono(path):
    sr, raw = wavfile.read(str(path))
    if raw.dtype.kind == "i":
        x = raw.astype(np.float64) / (np.iinfo(raw.dtype).max + 1)
    elif raw.dtype == np.uint8:
        x = (raw.astype(np.float64) - 128) / 128
    else:
        x = raw.astype(np.float64)
    return sr, (x.mean(axis=1) if x.ndim > 1 else x)


def measure(path, onset_db=-40.0):
    sr, x = load_mono(path)
    peak = np.max(np.abs(x)) + 1e-12
    ref = 1.0                          # dBFS mutlak; velocity karşılaştırması için
    thr = 10 ** (onset_db / 20)        # mutlak eşik: örnek bankası seviyesine göre
    above = np.where(np.abs(x) > thr)[0]
    onset_ms = float(1000 * above[0] / sr) if len(above) else None
    seg = x[: int(0.5 * sr)]
    return {
        "peak_db": round(float(20 * np.log10(peak / ref)), 2),
        "rms_db_ilk_500ms": round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)), 2),
        "onset_ms": None if onset_ms is None else round(onset_ms, 2),
    }


def main(folder, out, onset_db):
    table = defaultdict(dict)
    for p in sorted(Path(folder).glob("*.wav")):
        m = re.fullmatch(r"(.+)_v(\d{1,3})", p.stem)
        if not m:
            continue
        table[m.group(1)][int(m.group(2))] = measure(p, onset_db)
    res = {"guvenilirlik": "ölçüldü", "onset_esik_dbfs": onset_db, "enstrumanlar": {}}
    for inst, rows in table.items():
        vels = sorted(rows)
        rms = [rows[v]["rms_db_ilk_500ms"] for v in vels]
        mono = all(b >= a - 0.5 for a, b in zip(rms, rms[1:]))
        ons = [rows[v]["onset_ms"] for v in vels if rows[v]["onset_ms"] is not None]
        res["enstrumanlar"][inst] = {
            "velocity_tablosu": {str(v): rows[v] for v in vels},
            "dinamik_aralik_db": round(max(rms) - min(rms), 2) if rms else None,
            "velocity_monoton_artiyor": mono,
            "onset_ms_medyan": round(float(np.median(ons)), 2) if ons else None,
            "onset_ms_min_max": [min(ons), max(ons)] if ons else None,
        }
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    for inst, d in res["enstrumanlar"].items():
        print(f"{inst:28} aralık={d['dinamik_aralik_db']} dB  monoton={d['velocity_monoton_artiyor']}  onset~{d['onset_ms_medyan']} ms")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--out", required=True)
    ap.add_argument("--onset-db", type=float, default=-40.0)
    a = ap.parse_args()
    main(a.folder, a.out, a.onset_db)

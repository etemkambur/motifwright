#!/usr/bin/env python3
"""Referans/kendi render analizi → ANONİM 'özellik kartı' (JSON). Sıfır-taklit kuralının ölçeklenebilir yolu.

Ajan yalnızca bu kartı görür: dosya adı, sanatçı, parça adı KARTA YAZILMAZ (sadece içerik özeti kısa
hash'i). Karttaki her sayı 'ölçüldü' etiketlidir.

Gerekli: librosa, numpy, scipy.   Kullanım:
  python analyze_reference.py ses.wav --out reference_cards/ref_001.json [--label "karanlık-sinematik-yavaş"]
  python analyze_reference.py render.wav --own --out renders/t01_card.json
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

PC = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
# Krumhansl-Kessler tonalite profilleri
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def estimate_key(chroma_mean):
    c = np.asarray(chroma_mean, float)
    best = (-2, None, None)
    for tonic in range(12):
        for mode, prof in (("major", MAJ), ("minor", MIN)):
            r = np.corrcoef(c, np.roll(prof, tonic))[0, 1]
            if r > best[0]:
                best = (r, tonic, mode)
    return {"tonic": PC[best[1]], "mode": best[2], "confidence": round(float(best[0]), 3)}


def _templates():
    names, T = [], []
    for root in range(12):
        for q, third in (("", 4), ("m", 3)):
            v = np.zeros(12)
            v[[root, (root + third) % 12, (root + 7) % 12]] = 1
            names.append(PC[root] + q)
            T.append(v / np.linalg.norm(v))
    return names, np.array(T)


def chord_sequence(chroma_beats, beats_per_chord=4):
    """chroma_beats: (12, n_beat) -> her beats_per_chord vuruş için en yakın majör/minör üçlü."""
    names, T = _templates()
    out = []
    for i in range(0, chroma_beats.shape[1], beats_per_chord):
        seg = chroma_beats[:, i:i + beats_per_chord].mean(axis=1)
        n = np.linalg.norm(seg)
        out.append("N" if n < 1e-6 else names[int(np.argmax(T @ (seg / n)))])
    return out


def novelty_boundaries(chroma_beats, kernel=16, min_gap=16):
    from scipy.signal import find_peaks
    X = chroma_beats / (np.linalg.norm(chroma_beats, axis=0, keepdims=True) + 1e-9)
    S = X.T @ X
    n = S.shape[0]
    k = min(kernel, n // 4 * 2)
    if k < 4:
        return []
    h = k // 2
    sign = np.block([[np.ones((h, h)), -np.ones((h, h))], [-np.ones((h, h)), np.ones((h, h))]])
    nov = np.zeros(n)
    for i in range(h, n - h):
        nov[i] = (S[i - h:i + h, i - h:i + h] * sign).sum()
    nov = np.maximum(nov, 0)
    pk, _ = find_peaks(nov, height=nov.mean() + nov.std(), distance=min_gap)
    return [int(p) for p in pk]


def build_card(path, label=None, own=False):
    import librosa
    raw = Path(path).read_bytes()
    y, sr = librosa.load(path, sr=22050, mono=True)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    tempo = float(np.atleast_1d(tempo)[0])
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    cb = librosa.util.sync(chroma, beats, aggregate=np.median) if len(beats) > 8 else chroma
    key = estimate_key(chroma.mean(axis=1))
    chords = chord_sequence(cb)
    changes = sum(1 for a, b in zip(chords, chords[1:]) if a != b)
    S = np.abs(librosa.stft(y, n_fft=2048)) ** 2
    f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    tot = S.sum() + 1e-12
    edges = [(0, 60), (60, 250), (250, 1000), (1000, 4000), (4000, 10000), (10000, sr / 2 + 1)]
    bands = [round(float(100 * S[(f >= lo) & (f < hi)].sum() / tot), 3) for lo, hi in edges]
    rms = librosa.feature.rms(y=y)[0]
    db = 20 * np.log10(rms + 1e-9)
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    bar_s = 60.0 / max(tempo, 1) * 4
    hop_s = 512 / sr
    per_bar = max(int(bar_s / hop_s), 1)
    energy = [round(float(db[i:i + per_bar].mean()), 1) for i in range(0, len(db) - per_bar + 1, per_bar)]
    peaks = novelty_boundaries(cb)
    return {
        "schema": 1,
        "kimlik": hashlib.sha1(raw).hexdigest()[:8],        # içerik özeti; ad/sanatçı YOK
        "tip": "own" if own else "reference",
        "etiket": label,
        "sure_sn": round(len(y) / sr, 1),
        "tempo_bpm": round(tempo, 1),
        "tonalite": key,
        "akor_dongusu_ilk16": chords[:16],
        "akor_sayisi_farkli": len(set(chords)),
        "akor_degisim_orani": round(changes / max(len(chords) - 1, 1), 3),
        "ortalama_chroma": [round(float(x), 4) for x in chroma.mean(axis=1)],
        "bant_yuzde": dict(zip(["sub", "low", "lowmid", "mid", "high", "air"], bands)),
        "dinamik": {"rms_db_p10": round(float(np.percentile(db, 10)), 1), "rms_db_p90": round(float(np.percentile(db, 90)), 1)},
        "onset_yogunlugu": round(float(onset.mean()), 3),
        "enerji_olcu_basina_db": energy,
        "yapi_sinirlari_vurus": peaks,
        "guvenilirlik": "ölçüldü",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", help="soyut etiket (sanatçı/parça adı YAZMA)")
    ap.add_argument("--own", action="store_true")
    a = ap.parse_args()
    card = build_card(a.audio, a.label, a.own)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(card, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kart yazıldı: {a.out}  (tempo {card['tempo_bpm']}, {card['tonalite']['tonic']} {card['tonalite']['mode']})")


if __name__ == "__main__":
    main()

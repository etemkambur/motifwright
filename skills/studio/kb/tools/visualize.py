#!/usr/bin/env python3
"""Ajana 'kulak': mel-spektrogram + ölçü başı enerji + chroma görseli (PNG). Gerekli: librosa, matplotlib.
  python visualize.py render.wav --bpm 92 --out renders/t01_view.png
Ajan PNG'yi görsel olarak okur: 'doruk gerçekten doruk mu, yoksa 40 sn düz mü?'"""
import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
from pathlib import Path

import librosa
import librosa.display
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("audio")
ap.add_argument("--bpm", type=float, default=0)
ap.add_argument("--out", required=True)
a = ap.parse_args()

y, sr = librosa.load(a.audio, sr=22050, mono=True)
fig, ax = plt.subplots(3, 1, figsize=(14, 9), constrained_layout=True)
M = librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=sr, n_mels=96), ref=np.max)
librosa.display.specshow(M, sr=sr, x_axis="time", y_axis="mel", ax=ax[0])
ax[0].set_title("Mel-spektrogram")
rms = 20 * np.log10(librosa.feature.rms(y=y)[0] + 1e-9)
t = librosa.times_like(rms, sr=sr)
ax[1].plot(t, rms, lw=0.8)
if a.bpm:
    for b in np.arange(0, t[-1], 60 / a.bpm * 4):
        ax[1].axvline(b, color="gray", lw=0.3)
ax[1].set_title("Enerji (dBFS) — dikey çizgiler ölçü başları"); ax[1].set_xlim(0, t[-1])
C = librosa.feature.chroma_cqt(y=y, sr=sr)
librosa.display.specshow(C, sr=sr, x_axis="time", y_axis="chroma", ax=ax[2])
ax[2].set_title("Chroma (armonik içerik)")
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
fig.savefig(a.out, dpi=110)
print("yazıldı:", a.out)

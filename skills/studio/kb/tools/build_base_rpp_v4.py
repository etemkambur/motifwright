#!/usr/bin/env python3
"""Cozy Organic v4 Proje Şablonu Üreticisi: kb/templates/base_project_v4.RPP.

v4 ("Organik Botanik-Kozmik Cozy") Mimarisi:
  - 4 Güncel Stem Otobüsü (tümü -9.0 dB pre-master headroom = 0.354813 lin; pasif olanlar dışa aktarılmaz):
      1) Atmosphere_Pad   (bazı parçalarda tamamen pasif/boş kalabilir)
      2) Bass_Rhythm      (bas + organik perküsyon / fırça / shaker / tom)
      3) Pluck_Keys       (keçe/duvar piyano, Rhodes, gitarlar, arp, ukulele, marimba, handpan, celesta)
      4) Lead_Ensemble    (flüt, alto-flüt, klarnet, obua, okarina, solo/oda yaylıları, korno, kısık koro)
  - Yeni Miks & Reverb Mimarisi (ReaVerbate ve çoklu CHOWTapeModel YOK):
      - Return: Organic Room  (ReaEQ 220 Hz HPF -> DragonflyRoomReverb, kısa/samimi, Dry=0%)
      - Return: Warm Hall     (NCHAN 4, ReaEQ 240 Hz HPF -> DragonflyHallReverb K37 35 ms pre-delay
                               -> K39 ReaComp ch3-4 yan zincir ducking)
      - Return: Cosmic Space  (opsiyonel, 01 & 12 için: ReaEQ 260 Hz HPF -> ValhallaSupermassive Mix=100%, varsayılan mute)
  - Otobüs EQ / Dinamik:
      - Pluck_Keys: sabit 3.6 kHz kesimi YOK; temiz 68 Hz HPF + TDR Nova (3.2 kHz dinamik kontrol, Gain=0 dB)
      - Lead_Ensemble: sabit 3.6 kHz kesimi YOK; temiz 72 Hz HPF + TDR Nova (3.4 kHz dinamik kontrol, Gain=0 dB)
  - Master Zinciri (REAPER 7.86'da doğrulanmış):
      K38 (KanakaMSEncoder1 -> ReaEQ Side ch2 2x180 Hz 24 dB/okt HPF -> KanakaMS5)
      -> ReaEQ (temiz 26 Hz HPF)
      -> CHOWTapeModel (YALNIZCA Master'da, hafif temiz sıcaklık; hiss/noise/deg/chew/wow/flutter=0)
      -> TDR Kotelnikov (şeffaf glue, ReaComp yerine)
      -> ReaLimit (-1.0 dBTP, True Peak açık)

Kullanım:
  python tools/build_base_rpp_v4.py [--out templates/base_project_v4.RPP] [--bpm 86]
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import base64
import struct
import uuid
from pathlib import Path

import build_base_rpp as bbr

HERE = Path(__file__).resolve().parent
KB = HERE.parent
DEFAULT_OUT = KB / "templates" / "base_project_v4.RPP"

STEM_HEADROOM_DB = -9.0
STEM_HEADROOM_LIN = 10.0 ** (STEM_HEADROOM_DB / 20.0)  # 0.354813

# REAPER 7.86'da doğrulanmış ReaLimit (-1.0 dBTP, TRUEPEAK=1, CEILING=-1.0)
REALIMIT_M1DBTP_VST = """      <VST "VST: ReaLimit (Cockos)" realimit.dll 0 "" 1919708532<565354726C6D747265616C696D697400> ""
      dG1scu5e7f4CAAAAAQAAAAAAAAACAAAAAAAAAAIAAAABAAAAAAAAAAIAAAAAAAAAMAAAAAEAAAAAABAA
      AwAAAAEAAAAAAAAAAAD4vgAAAAAAAPC/AgAAAAACAAAAAAAAAAAAAD+fduMQw8Y/
      AAAQAAAA
      >"""

# REAPER 7.86'da doğrulanmış K39 ReaComp ch3-4 yan zincir ducking (SignIn=Aux L+R, Thr~-22dB, Ratio~3:1, Atk 15ms, Rel 180ms)
REACOMP_K39_SIDECHAIN_VST = """      <VST "VST: ReaComp (Cockos)" reacomp.dll 0 "" 1919247213<5653547265636D726561636F6D700000> ""
      bWNlcu9e7f4EAAAAAQAAAAAAAAACAAAAAAAAAAQAAAAAAAAACAAAAAAAAAACAAAAAQAAAAAAAAACAAAAAAAAAFwAAAAAAAAAAAAQAA==
      776t3g3wrd4K16M9CtejPI/C9Ty8dBM9AAAAAAAAAAAAAIA/AAAAAIzU8ToAAAAAnNEHMwAAgD8AAAAAzcxMPY/C9T0AAAAAAAAAAAAAgD4AAAAAAAAAAAAAAAA=
      AAAQAAAA
      >"""

# REAPER 7.86'da doğrulanmış ValhallaSupermassive (Mix=100%, Msec, Delay=276ms, Warp=35%, Feedback=65%, Density=82%, LowCut=250Hz, HighCut=8120Hz)
VALHALLA_COSMIC_SPACE_VST = """      <VST "VST3: ValhallaSupermassive (Valhalla DSP, LLC)" ValhallaSupermassive.vst3 0 "" 588216008{565354734D617376616C68616C6C6173} ""
      yHYPI+5e7f4CAAAAAQAAAAAAAAACAAAAAAAAAAIAAAABAAAAAAAAAAIAAAAAAAAAPgMAAAEAAAD//wAA
      LgMAAAEAAABWc3RXAAAACAAAAAEAAAAAQ2NuSwAAAxZGQkNoAAAAAnNNYXMABgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACflZDMiE5AgAAPD94bWwgdmVyc2lvbj0iMS4w
      IiBlbmNvZGluZz0iVVRGLTgiPz4gPFZhbGhhbGxhU3VwZXJtYXNzaXZlIHBsdWdpblZlcnNpb249IjYuMC4wdjIiIHByZXNldE5hbWU9IkRlZmF1bHQiIE1peD0iMS4wIiBEZWxheVN5bmM9IjAuMjUiIERlbGF5Tm90ZT0iMC4yODU3MTQyOTg0ODY3MDk2IiBEZWxheV9Ncz0iMC40NjAwMDAwMDgzNDQ2NTAzIiBEZWxheVdhcnA9IjAuMzQ5OTk5OTk0MDM5NTM1NSIgQ2xl
      YXI9IjEuMCIgRmVlZGJhY2s9IjAuNjQ5OTk5OTc2MTU4MTQyMSIgRGVuc2l0eT0iMC44MTk5OTk5OTI4NDc0NDI2IiBXaWR0aD0iMC44NTAwMDAwMjM4NDE4NTc5IiBMb3dDdXQ9IjAuMTE5OTk5OTk3MzE3NzkxIiBIaWdoQ3V0PSIwLjQwMDAwMDAwNTk2MDQ2NDUiIE1vZFJhdGU9IjAuMjE5OTk5OTk4ODA3OTA3MSIgTW9kRGVwdGg9IjAuMzAwMDAwMDExOTIwOTI5IiBN
      b2RlPSIwLjA0MTY2NjY2NzkwODQzMDEiIFJlc2VydmVkMT0iMC4wIiBSZXNlcnZlZDI9IjAuMCIgUmVzZXJ2ZWQzPSIwLjAiIFJlc2VydmVkND0iMC4wIiBtaXhMb2NrPSIwIiB1aVdpZHRoPSI4MjAiIHVpSGVpZ2h0PSI0MzUiLz4AAAAAAAAAAABKVUNFUHJpdmF0ZURhdGEAAQFCeXBhc3MAAQEDAB0AAAAAAAAASlVDRVByaXZhdGVEYXRhAAAAAAAAAAA=
      AAAAAAAA
      >"""

# REAPER 7.86'da doğrulanmış TDR Nova — Pluck_Keys (Band 3 @ 3.2 kHz, Q=0.77, Gain=0.0 dB, Dyn=On, Thr=-20 dB, Ratio=2.0)
TDR_NOVA_PLUCK_KEYS_VST = """      <VST "VST3: TDR Nova (Tokyo Dawn Labs)" "TDR Nova.vst3" 0 "" 1561116758{56535454643561746472206E6F766100} ""
      VsAMXe5e7f4EAAAAAQAAAAAAAAACAAAAAAAAAAQAAAAAAAAACAAAAAAAAAACAAAAAQAAAAAAAAACAAAAAAAAAGgOAAABAAAA//8AAA==
      WA4AAAEAAABWc3RXAAAACAAAAAEAAAAAQ2NuSwAADkBGQkNoAAAAAlRkNWEAAgIDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAANqFZDMiGADQAAPD94bWwgdmVyc2lvbj0iMS4w
      IiBlbmNvZGluZz0iVVRGLTgiPz4gPFREUk5vdmEgYmFuZFNlbGVjdGVkXzE9Ik9uIiBiYW5kQWN0aXZlXzE9Ik9mZiIgYmFuZEdhaW5fMT0iMC4wIiBiYW5kUV8xPSIwLjQwIiBiYW5kRnJlcV8xPSI4MCIgYmFuZFR5cGVfMT0iQmVsbCIgYmFuZER5bkFjdGl2ZV8xPSJPZmYiIGJhbmREeW5UaHJlc2hvbGRfMT0iMC4wIiBiYW5kRHluUmF0aW9fMT0iMi4wIiBiYW5kRHlu
      U3BsaXRfMT0iT24iIGJhbmREeW5BdHRhY2tfMT0iMjAiIGJhbmREeW5SZWxlYXNlXzE9IjIwMCIgYmFuZFNlbGVjdGVkXzI9Ik9mZiIgYmFuZEFjdGl2ZV8yPSJPZmYiIGJhbmRHYWluXzI9IjAuMCIgYmFuZFFfMj0iMC42MCIgYmFuZEZyZXFfMj0iNDAwIiBiYW5kVHlwZV8yPSJCZWxsIiBiYW5kRHluQWN0aXZlXzI9Ik9mZiIgYmFuZER5blRocmVzaG9sZF8yPSIwLjAi
      IGJhbmREeW5SYXRpb18yPSIyLjAiIGJhbmREeW5TcGxpdF8yPSJPbiIgYmFuZER5bkF0dGFja18yPSIxMCIgYmFuZER5blJlbGVhc2VfMj0iMTgwIiBiYW5kU2VsZWN0ZWRfMz0iT2ZmIiBiYW5kQWN0aXZlXzM9Ik9uIiBiYW5kR2Fpbl8zPSIwLjAiIGJhbmRRXzM9IjAuNzciIGJhbmRGcmVxXzM9IjMyMDAiIGJhbmRUeXBlXzM9IkJlbGwiIGJhbmREeW5BY3RpdmVfMz0i
      T24iIGJhbmREeW5UaHJlc2hvbGRfMz0iLTIwLjAiIGJhbmREeW5SYXRpb18zPSIyLjAiIGJhbmREeW5TcGxpdF8zPSJPbiIgYmFuZER5bkF0dGFja18zPSI1LjAiIGJhbmREeW5SZWxlYXNlXzM9IjE2MCIgYmFuZFNlbGVjdGVkXzQ9Ik9mZiIgYmFuZEFjdGl2ZV80PSJPZmYiIGJhbmRHYWluXzQ9IjAuMCIgYmFuZFFfND0iMC42MCIgYmFuZEZyZXFfND0iNjAwMCIgYmFu
      ZFR5cGVfND0iSGlnaCBTIiBiYW5kRHluQWN0aXZlXzQ9Ik9mZiIgYmFuZER5blRocmVzaG9sZF80PSIwLjAiIGJhbmREeW5SYXRpb180PSIyLjAiIGJhbmREeW5TcGxpdF80PSJPbiIgYmFuZER5bkF0dGFja180PSI0LjAiIGJhbmREeW5SZWxlYXNlXzQ9IjIzIiBocFNlbGVjdGVkX21hc3Rlcj0iT2ZmIiBocEFjdGl2ZV9tYXN0ZXI9Ik9mZiIgaHBGcmVxX21hc3Rlcj0i
      MTUiIGhwVHlwZV9tYXN0ZXI9IjI0ZEIvb2N0IiBscFNlbGVjdGVkX21hc3Rlcj0iT2ZmIiBscEFjdGl2ZV9tYXN0ZXI9Ik9mZiIgbHBGcmVxX21hc3Rlcj0iMzAwMDAiIGxwVHlwZV9tYXN0ZXI9IjI0ZEIvb2N0IiBiYW5kR2Fpbl93aWRlPSIwLjAiIGJhbmREeW5BY3RpdmVfd2lkZT0iT2ZmIiBiYW5kRHluVGhyZXNob2xkX3dpZGU9IjAuMCIgYmFuZER5blJhdGlvX3dp
      ZGU9IjEuNSIgYmFuZER5bkF0dGFja193aWRlPSI4LjAiIGJhbmREeW5SZWxlYXNlX3dpZGU9IjIwMCIgYnlwYXNzX21hc3Rlcj0iT2ZmIiBkZWx0YV9tYXN0ZXI9Ik9mZiIgZHJ5TWl4X21hc3Rlcj0iMC4wIiBnYWluX21hc3Rlcj0iMC4wIiBlcUF1dG9HYWluUGFyYW09Ik9mZiIgcXVhbGl0eVBhcmFtPSJQcmVjaXNlLSIgY2hhbm5lbHNQYXJhbT0iU3RlcmVvIiBhbmFs
      eXplck1vZGVQYXJhbT0iQW5hbHl6ZXI6IEluIiBkaXNwbGF5RXFSYW5nZVBhcmFtPSItLysgMTIgZEIiIGRpc3BsYXlGRlRSYW5nZVBhcmFtPSI0OCBkQiIgc2lkZWNoYWluTW9kZVBhcmFtPSJJbnQgU0MiIGFuYWx5emVyU3BlZWRQYXJhbT0iTm9ybWFsIiBzb2xvPSJPZmYiPjxsb2dpY2FsIGJhbmRTZWxlY3RlZF8xPSIxLjAiIGJhbmRBY3RpdmVfMT0iMC4wIiBiYW5k
      R2Fpbl8xPSIwLjAiIGJhbmRRXzE9IjAuNCIgYmFuZEZyZXFfMT0iODAuMCIgYmFuZFR5cGVfMT0iMS4wIiBiYW5kRHluQWN0aXZlXzE9IjAuMCIgYmFuZER5blRocmVzaG9sZF8xPSIwLjAiIGJhbmREeW5SYXRpb18xPSIyLjAiIGJhbmREeW5TcGxpdF8xPSIxLjAiIGJhbmREeW5BdHRhY2tfMT0iMjAuMCIgYmFuZER5blJlbGVhc2VfMT0iMjAwLjAiIGJhbmRTZWxlY3Rl
      ZF8yPSIwLjAiIGJhbmRBY3RpdmVfMj0iMC4wIiBiYW5kR2Fpbl8yPSIwLjAiIGJhbmRRXzI9IjAuNiIgYmFuZEZyZXFfMj0iNDAwLjAiIGJhbmRUeXBlXzI9IjEuMCIgYmFuZER5bkFjdGl2ZV8yPSIwLjAiIGJhbmREeW5UaHJlc2hvbGRfMj0iMC4wIiBiYW5kRHluUmF0aW9fMj0iMi4wIiBiYW5kRHluU3BsaXRfMj0iMS4wIiBiYW5kRHluQXR0YWNrXzI9IjEwLjAiIGJh
      bmREeW5SZWxlYXNlXzI9IjE4MC4wIiBiYW5kU2VsZWN0ZWRfMz0iMC4wIiBiYW5kQWN0aXZlXzM9IjEuMCIgYmFuZEdhaW5fMz0iMC4wIiBiYW5kUV8zPSIwLjc3NDU5NjY2OTI0MTQ4MzQiIGJhbmRGcmVxXzM9IjMxODcuMzY0MDM3MTM3NjQ3IiBiYW5kVHlwZV8zPSIxLjAiIGJhbmREeW5BY3RpdmVfMz0iMS4wIiBiYW5kRHluVGhyZXNob2xkXzM9Ii0xOS45OTk5OTg4
      MDc5MDcxIiBiYW5kRHluUmF0aW9fMz0iMi4wIiBiYW5kRHluU3BsaXRfMz0iMS4wIiBiYW5kRHluQXR0YWNrXzM9IjUuMCIgYmFuZER5blJlbGVhc2VfMz0iMTYwLjAiIGJhbmRTZWxlY3RlZF80PSIwLjAiIGJhbmRBY3RpdmVfND0iMC4wIiBiYW5kR2Fpbl80PSIwLjAiIGJhbmRRXzQ9IjAuNiIgYmFuZEZyZXFfND0iNjAwMC4wIiBiYW5kVHlwZV80PSIyLjAiIGJhbmRE
      eW5BY3RpdmVfND0iMC4wIiBiYW5kRHluVGhyZXNob2xkXzQ9IjAuMCIgYmFuZER5blJhdGlvXzQ9IjIuMCIgYmFuZER5blNwbGl0XzQ9IjEuMCIgYmFuZER5bkF0dGFja180PSI0LjAiIGJhbmREeW5SZWxlYXNlXzQ9IjIzLjAiIGhwU2VsZWN0ZWRfbWFzdGVyPSIwLjAiIGhwQWN0aXZlX21hc3Rlcj0iMC4wIiBocEZyZXFfbWFzdGVyPSIxNS4wIiBocFR5cGVfbWFzdGVy
      PSIyLjAiIGxwU2VsZWN0ZWRfbWFzdGVyPSIwLjAiIGxwQWN0aXZlX21hc3Rlcj0iMC4wIiBscEZyZXFfbWFzdGVyPSIzMDAwMC4wIiBscFR5cGVfbWFzdGVyPSIyLjAiIGJhbmRHYWluX3dpZGU9IjAuMCIgYmFuZER5bkFjdGl2ZV93aWRlPSIwLjAiIGJhbmREeW5UaHJlc2hvbGRfd2lkZT0iMC4wIiBiYW5kRHluUmF0aW9fd2lkZT0iMS41IiBiYW5kRHluQXR0YWNrX3dp
      ZGU9IjguMCIgYmFuZER5blJlbGVhc2Vfd2lkZT0iMjAwLjAiIGJ5cGFzc19tYXN0ZXI9IjAuMCIgZGVsdGFfbWFzdGVyPSIwLjAiIGRyeU1peF9tYXN0ZXI9IjAuMCIgZ2Fpbl9tYXN0ZXI9IjAuMCIgZXFBdXRvR2FpblBhcmFtPSIwLjAiIHF1YWxpdHlQYXJhbT0iMi4wIiBjaGFubmVsc1BhcmFtPSIxLjAiIGFuYWx5emVyTW9kZVBhcmFtPSIwLjAiIGRpc3BsYXlFcVJh
      bmdlUGFyYW09IjAuMCIgZGlzcGxheUZGVFJhbmdlUGFyYW09IjAuMCIgc2lkZWNoYWluTW9kZVBhcmFtPSIwLjAiIGFuYWx5emVyU3BlZWRQYXJhbT0iMS4wIiBzb2xvPSIwLjAiLz48cHJlc2V0cyBhY3RpdmU9IjEiPjxwcmVzZXQgX05vXz0iMSIgX05hbWVfPSJEZWZhdWx0Ii8+PC9wcmVzZXRzPjxBIF9BY3RpdmVfPSIxIi8+PEIgX0FjdGl2ZV89IjAiIF9MaW5rZWRf
      PSIxIi8+PHVuZG8vPjxpbmZvIHZlcnNpb249IjIuMi4zIi8+PHBhcmFtIGluc3RhbmNlPSJURFIgTm92YSAoMSkiLz48L1REUk5vdmE+AAAAAAAAAAAAAAAAAAAAAABKVUNFUHJpdmF0ZURhdGEAAAAAAAAAAA==
      AAAAAAAA
      >"""

# REAPER 7.86'da doğrulanmış TDR Nova — Lead_Ensemble (Band 3 @ 3.4 kHz, Q=0.77, Gain=0.0 dB, Dyn=On, Thr=-18.3 dB, Ratio=2.0)
TDR_NOVA_LEAD_ENSEMBLE_VST = """      <VST "VST3: TDR Nova (Tokyo Dawn Labs)" "TDR Nova.vst3" 0 "" 1561116758{56535454643561746472206E6F766100} ""
      VsAMXe5e7f4EAAAAAQAAAAAAAAACAAAAAAAAAAQAAAAAAAAACAAAAAAAAAACAAAAAQAAAAAAAAACAAAAAAAAAGgOAAABAAAA//8AAA==
      WA4AAAEAAABWc3RXAAAACAAAAAEAAAAAQ2NuSwAADkBGQkNoAAAAAlRkNWEAAgIDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAANqFZDMiGADQAAPD94bWwgdmVyc2lvbj0iMS4w
      IiBlbmNvZGluZz0iVVRGLTgiPz4gPFREUk5vdmEgYmFuZFNlbGVjdGVkXzE9Ik9uIiBiYW5kQWN0aXZlXzE9Ik9mZiIgYmFuZEdhaW5fMT0iMC4wIiBiYW5kUV8xPSIwLjQwIiBiYW5kRnJlcV8xPSI4MCIgYmFuZFR5cGVfMT0iQmVsbCIgYmFuZER5bkFjdGl2ZV8xPSJPZmYiIGJhbmREeW5UaHJlc2hvbGRfMT0iMC4wIiBiYW5kRHluUmF0aW9fMT0iMi4wIiBiYW5kRHlu
      U3BsaXRfMT0iT24iIGJhbmREeW5BdHRhY2tfMT0iMjAiIGJhbmREeW5SZWxlYXNlXzE9IjIwMCIgYmFuZFNlbGVjdGVkXzI9Ik9mZiIgYmFuZEFjdGl2ZV8yPSJPZmYiIGJhbmRHYWluXzI9IjAuMCIgYmFuZFFfMj0iMC42MCIgYmFuZEZyZXFfMj0iNDAwIiBiYW5kVHlwZV8yPSJCZWxsIiBiYW5kRHluQWN0aXZlXzI9Ik9mZiIgYmFuZER5blRocmVzaG9sZF8yPSIwLjAi
      IGJhbmREeW5SYXRpb18yPSIyLjAiIGJhbmREeW5TcGxpdF8yPSJPbiIgYmFuZER5bkF0dGFja18yPSIxMCIgYmFuZER5blJlbGVhc2VfMj0iMTgwIiBiYW5kU2VsZWN0ZWRfMz0iT2ZmIiBiYW5kQWN0aXZlXzM9Ik9uIiBiYW5kR2Fpbl8zPSIwLjAiIGJhbmRRXzM9IjAuNzciIGJhbmRGcmVxXzM9IjM0MDAiIGJhbmRUeXBlXzM9IkJlbGwiIGJhbmREeW5BY3RpdmVfMz0i
      T24iIGJhbmREeW5UaHJlc2hvbGRfMz0iLTE4LjMiIGJhbmREeW5SYXRpb18zPSIyLjAiIGJhbmREeW5TcGxpdF8zPSJPbiIgYmFuZER5bkF0dGFja18zPSI1LjAiIGJhbmREeW5SZWxlYXNlXzM9IjE2MCIgYmFuZFNlbGVjdGVkXzQ9Ik9mZiIgYmFuZEFjdGl2ZV80PSJPZmYiIGJhbmRHYWluXzQ9IjAuMCIgYmFuZFFfND0iMC42MCIgYmFuZEZyZXFfND0iNjAwMCIgYmFu
      ZFR5cGVfND0iSGlnaCBTIiBiYW5kRHluQWN0aXZlXzQ9Ik9mZiIgYmFuZER5blRocmVzaG9sZF80PSIwLjAiIGJhbmREeW5SYXRpb180PSIyLjAiIGJhbmREeW5TcGxpdF80PSJPbiIgYmFuZER5bkF0dGFja180PSI0LjAiIGJhbmREeW5SZWxlYXNlXzQ9IjIzIiBocFNlbGVjdGVkX21hc3Rlcj0iT2ZmIiBocEFjdGl2ZV9tYXN0ZXI9Ik9mZiIgaHBGcmVxX21hc3Rlcj0i
      MTUiIGhwVHlwZV9tYXN0ZXI9IjI0ZEIvb2N0IiBscFNlbGVjdGVkX21hc3Rlcj0iT2ZmIiBscEFjdGl2ZV9tYXN0ZXI9Ik9mZiIgbHBGcmVxX21hc3Rlcj0iMzAwMDAiIGxwVHlwZV9tYXN0ZXI9IjI0ZEIvb2N0IiBiYW5kR2Fpbl93aWRlPSIwLjAiIGJhbmREeW5BY3RpdmVfd2lkZT0iT2ZmIiBiYW5kRHluVGhyZXNob2xkX3dpZGU9IjAuMCIgYmFuZER5blJhdGlvX3dp
      ZGU9IjEuNSIgYmFuZER5bkF0dGFja193aWRlPSI4LjAiIGJhbmREeW5SZWxlYXNlX3dpZGU9IjIwMCIgYnlwYXNzX21hc3Rlcj0iT2ZmIiBkZWx0YV9tYXN0ZXI9Ik9mZiIgZHJ5TWl4X21hc3Rlcj0iMC4wIiBnYWluX21hc3Rlcj0iMC4wIiBlcUF1dG9HYWluUGFyYW09Ik9mZiIgcXVhbGl0eVBhcmFtPSJQcmVjaXNlLSIgY2hhbm5lbHNQYXJhbT0iU3RlcmVvIiBhbmFs
      eXplck1vZGVQYXJhbT0iQW5hbHl6ZXI6IEluIiBkaXNwbGF5RXFSYW5nZVBhcmFtPSItLysgMTIgZEIiIGRpc3BsYXlGRlRSYW5nZVBhcmFtPSI0OCBkQiIgc2lkZWNoYWluTW9kZVBhcmFtPSJJbnQgU0MiIGFuYWx5emVyU3BlZWRQYXJhbT0iTm9ybWFsIiBzb2xvPSJPZmYiPjxsb2dpY2FsIGJhbmRTZWxlY3RlZF8xPSIxLjAiIGJhbmRBY3RpdmVfMT0iMC4wIiBiYW5k
      R2Fpbl8xPSIwLjAiIGJhbmRRXzE9IjAuNCIgYmFuZEZyZXFfMT0iODAuMCIgYmFuZFR5cGVfMT0iMS4wIiBiYW5kRHluQWN0aXZlXzE9IjAuMCIgYmFuZER5blRocmVzaG9sZF8xPSIwLjAiIGJhbmREeW5SYXRpb18xPSIyLjAiIGJhbmREeW5TcGxpdF8xPSIxLjAiIGJhbmREeW5BdHRhY2tfMT0iMjAuMCIgYmFuZER5blJlbGVhc2VfMT0iMjAwLjAiIGJhbmRTZWxlY3Rl
      ZF8yPSIwLjAiIGJhbmRBY3RpdmVfMj0iMC4wIiBiYW5kR2Fpbl8yPSIwLjAiIGJhbmRRXzI9IjAuNiIgYmFuZEZyZXFfMj0iNDAwLjAiIGJhbmRUeXBlXzI9IjEuMCIgYmFuZER5bkFjdGl2ZV8yPSIwLjAiIGJhbmREeW5UaHJlc2hvbGRfMj0iMC4wIiBiYW5kRHluUmF0aW9fMj0iMi4wIiBiYW5kRHluU3BsaXRfMj0iMS4wIiBiYW5kRHluQXR0YWNrXzI9IjEwLjAiIGJh
      bmREeW5SZWxlYXNlXzI9IjE4MC4wIiBiYW5kU2VsZWN0ZWRfMz0iMC4wIiBiYW5kQWN0aXZlXzM9IjEuMCIgYmFuZEdhaW5fMz0iMC4wIiBiYW5kUV8zPSIwLjc3NDU5NjY2OTI0MTQ4MzQiIGJhbmRGcmVxXzM9IjM0MDYuMDI3OTQyNjE5OTgiIGJhbmRUeXBlXzM9IjEuMCIgYmFuZER5bkFjdGl2ZV8zPSIxLjAiIGJhbmREeW5UaHJlc2hvbGRfMz0iLTE4LjM0OTk5OTE4
      OTM3NjgzIiBiYW5kRHluUmF0aW9fMz0iMi4wIiBiYW5kRHluU3BsaXRfMz0iMS4wIiBiYW5kRHluQXR0YWNrXzM9IjUuMCIgYmFuZER5blJlbGVhc2VfMz0iMTYwLjAiIGJhbmRTZWxlY3RlZF80PSIwLjAiIGJhbmRBY3RpdmVfND0iMC4wIiBiYW5kR2Fpbl80PSIwLjAiIGJhbmRRXzQ9IjAuNiIgYmFuZEZyZXFfND0iNjAwMC4wIiBiYW5kVHlwZV80PSIyLjAiIGJhbmRE
      eW5BY3RpdmVfND0iMC4wIiBiYW5kRHluVGhyZXNob2xkXzQ9IjAuMCIgYmFuZER5blJhdGlvXzQ9IjIuMCIgYmFuZER5blNwbGl0XzQ9IjEuMCIgYmFuZER5bkF0dGFja180PSI0LjAiIGJhbmREeW5SZWxlYXNlXzQ9IjIzLjAiIGhwU2VsZWN0ZWRfbWFzdGVyPSIwLjAiIGhwQWN0aXZlX21hc3Rlcj0iMC4wIiBocEZyZXFfbWFzdGVyPSIxNS4wIiBocFR5cGVfbWFzdGVy
      PSIyLjAiIGxwU2VsZWN0ZWRfbWFzdGVyPSIwLjAiIGxwQWN0aXZlX21hc3Rlcj0iMC4wIiBscEZyZXFfbWFzdGVyPSIzMDAwMC4wIiBscFR5cGVfbWFzdGVyPSIyLjAiIGJhbmRHYWluX3dpZGU9IjAuMCIgYmFuZER5bkFjdGl2ZV93aWRlPSIwLjAiIGJhbmREeW5UaHJlc2hvbGRfd2lkZT0iMC4wIiBiYW5kRHluUmF0aW9fd2lkZT0iMS41IiBiYW5kRHluQXR0YWNrX3dp
      ZGU9IjguMCIgYmFuZER5blJlbGVhc2Vfd2lkZT0iMjAwLjAiIGJ5cGFzc19tYXN0ZXI9IjAuMCIgZGVsdGFfbWFzdGVyPSIwLjAiIGRyeU1peF9tYXN0ZXI9IjAuMCIgZ2Fpbl9tYXN0ZXI9IjAuMCIgZXFBdXRvR2FpblBhcmFtPSIwLjAiIHF1YWxpdHlQYXJhbT0iMi4wIiBjaGFubmVsc1BhcmFtPSIxLjAiIGFuYWx5emVyTW9kZVBhcmFtPSIwLjAiIGRpc3BsYXlFcVJh
      bmdlUGFyYW09IjAuMCIgZGlzcGxheUZGVFJhbmdlUGFyYW09IjAuMCIgc2lkZWNoYWluTW9kZVBhcmFtPSIwLjAiIGFuYWx5emVyU3BlZWRQYXJhbT0iMS4wIiBzb2xvPSIwLjAiLz48cHJlc2V0cyBhY3RpdmU9IjEiPjxwcmVzZXQgX05vXz0iMSIgX05hbWVfPSJEZWZhdWx0Ii8+PC9wcmVzZXRzPjxBIF9BY3RpdmVfPSIxIi8+PEIgX0FjdGl2ZV89IjAiIF9MaW5rZWRf
      PSIxIi8+PHVuZG8vPjxpbmZvIHZlcnNpb249IjIuMi4zIi8+PHBhcmFtIGluc3RhbmNlPSJURFIgTm92YSAoMSkiLz48L1REUk5vdmE+AAAAAAAAAAAAAAAAAAAAAABKVUNFUHJpdmF0ZURhdGEAAAAAAAAAAA==
      AAAAAAAA
      >"""

# REAPER 7.86'da doğrulanmış TDR Kotelnikov — Master Şeffaf Glue (Thr -12.5 dB, Ratio 1.6:1, Knee 4 dB, Atk 18ms, Rel Peak 93ms / RMS 264ms, SC HP 112Hz)
TDR_KOTELNIKOV_MASTER_VST = """    <VST "VST3: TDR Kotelnikov (Tokyo Dawn Labs)" "TDR Kotelnikov.vst3" 0 "" 352202470{56535454643936746472206B6F74656C} ""
    5i7+FO5e7f4CAAAAAQAAAAAAAAACAAAAAAAAAAIAAAABAAAAAAAAAAIAAAAAAAAAoAUAAAEAAAD//wAA
    kAUAAAEAAABWc3RXAAAACAAAAAEAAAAAQ2NuSwAABXhGQkNoAAAAAlRkOTYAAQYHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAE4FZDMiG4BAAAPD94bWwgdmVyc2lvbj0iMS4w
    IiBlbmNvZGluZz0iVVRGLTgiPz4gPFREUktvdGVsbmlrb3YgdGhyZXNob2xkUGFyYW09Ii0xMi41IiBwZWFrQ3Jlc3RQYXJhbT0iMy45IiBzb2Z0S25lZVBhcmFtPSI0LjAiIHJhdGlvUGFyYW09IjEuNiIgYXR0YWNrUGFyYW09IjE4IiByZWxlYXNlUGVha1BhcmFtPSI5MyIgcmVsZWFzZVJNU1BhcmFtPSIyNjQiIG1ha2VVcFBhcmFtPSIwLjAiIGRyeU1peFBhcmFtPSJv
    ZmYiIGRyeVdldFBhcmFtPSIwLjAiIGRyeU1peE1vZGVQYXJhbT0iRHJ5IE1peCIgb3V0R2FpblBhcmFtPSIwLjAiIGtleUhQRnJlcXVlbmN5UGFyYW09IjExMiIga2V5SFBTbG9wZVBhcmFtPSIzZEIvb2N0IiBrZXlTdGVyZW9EaWZmUGFyYW09IjUwIiBkZWx0YVBhcmFtPSJPZmYiIGJ5cGFzc1BhcmFtPSJPZmYiIHF1YWxpdHlQYXJhbT0iUHJlY2lzZSIgbW9kZVBhcmFt
    PSJTdGVyZW8iIGdyRGlzcFNjYWxlUGFyYW09IjAiIGdyRGlzcE1vZGVQYXJhbT0iR2FpbiBSZWR1Y3Rpb24iPjxsb2dpY2FsIHRocmVzaG9sZFBhcmFtPSItMTIuNSIgcGVha0NyZXN0UGFyYW09IjMuODk5OTk5NzM3NzM5NTYzIiBzb2Z0S25lZVBhcmFtPSI0LjAiIHJhdGlvUGFyYW09IjEuNiIgYXR0YWNrUGFyYW09IjE4LjI5NzU3NDk5NTEyOTkzIiByZWxlYXNlUGVh
    a1BhcmFtPSI5Mi41NjE5NjU0OTM3NjQwNSIgcmVsZWFzZVJNU1BhcmFtPSIyNjMuNjUxMzUwNjA2MDYyOCIgbWFrZVVwUGFyYW09IjAuMCIgZHJ5TWl4UGFyYW09Ii02MC4wIiBkcnlXZXRQYXJhbT0iMC4wIiBkcnlNaXhNb2RlUGFyYW09IjAuMCIgb3V0R2FpblBhcmFtPSIwLjAiIGtleUhQRnJlcXVlbmN5UGFyYW09IjExMS44MDMzOTg4NzQ5ODk1IiBrZXlIUFNsb3Bl
    UGFyYW09IjEuMCIga2V5U3RlcmVvRGlmZlBhcmFtPSI1MC4wIiBkZWx0YVBhcmFtPSIwLjAiIGJ5cGFzc1BhcmFtPSIwLjAiIHF1YWxpdHlQYXJhbT0iMS4wIiBtb2RlUGFyYW09IjEuMCIgZ3JEaXNwU2NhbGVQYXJhbT0iMC4wIiBnckRpc3BNb2RlUGFyYW09IjAuMCIvPjxwcmVzZXRzIGFjdGl2ZT0iMSI+PHByZXNldCBfTm9fPSIxIiBfTmFtZV89IkRlZmF1bHQiLz48
    L3ByZXNldHM+PEEgX0FjdGl2ZV89IjEiLz48QiBfQWN0aXZlXz0iMCIgX0xpbmtlZF89IjEiLz48dW5kby8+PGluZm8gdmVyc2lvbj0iMS42LjciLz48cGFyYW0gaW5zdGFuY2U9IlREUiBLb3RlbG5pa292ICgxKSIvPjwvVERSS290ZWxuaWtvdj4AAAAAAAAAAAAAAAAAAAAAAEpVQ0VQcml2YXRlRGF0YQAAAAAAAAAA
    AAAAAAAA
    >"""


def deterministic_guid_v4(name: str) -> str:
    return "{" + str(uuid.uuid5(uuid.NAMESPACE_DNS, f"besteci.base_rpp_v4.{name}")).upper() + "}"


def _build_dpf_vst3(
    vst_header: str,
    pin_prefix_hex: str,
    preset_name: str,
    params: list[tuple[str, str]],
    indent: str = "      ",
) -> str:
    """DISTRHO Plugin Framework (Dragonfly Reverb) VST3 binary state üretir (REAPER 7.86 doğrulandı)."""
    tokens = ["__dpf_state_begin__", "preset", preset_name, "__dpf_state_end__", "__dpf_parameters_begin__"]
    for k, v in params:
        tokens.extend([k, str(v)])
    tokens.append("__dpf_parameters_end__")
    body = ("\x00".join(tokens) + "\x00").encode("ascii")
    raw = struct.pack("<II", len(body) + 1, 1) + body + b"\xfe" + b"\x00" * 9
    hdr = bytes.fromhex(pin_prefix_hex) + struct.pack("<I", len(raw)) + bytes.fromhex("01000000ffff0000")
    hdr_b64 = base64.b64encode(hdr).decode("ascii")
    raw_b64 = base64.b64encode(raw).decode("ascii")
    lines = [raw_b64[i : i + 128] for i in range(0, len(raw_b64), 128)]
    payload = f"\n{indent}".join([hdr_b64, *lines, "AAAAAAAA"])
    return f"{indent}{vst_header}\n{indent}{payload}\n{indent}>"


def build_dragonfly_room_organic_vst(indent: str = "      ") -> str:
    """Organic Room (kısa/samimi): Dry=0%, Early=35%, Late=55%, Size=13m, Predelay=10ms, Decay=0.75s, LowCut=198Hz."""
    return _build_dpf_vst3(
        '<VST "VST3: Dragonfly Room Reverb (Michael Willis)" DragonflyRoomReverb.vst3 0 "" 1543831848{445046206173636C3272666400000000} ""',
        "2801055cee5eedfe02000000010000000000000002000000000000000200000001000000000000000200000000000000",
        "Medium Clear Room",
        [
            ("dry_level", "0"),
            ("early_level", "35"),
            ("early_send", "25"),
            ("late_level", "55"),
            ("size", "13"),
            ("width", "95"),
            ("predelay", "10"),
            ("decay", "0.75"),
            ("diffuse", "70"),
            ("spin", "0.8"),
            ("wander", "40"),
            ("in_high_cut", "9250"),
            ("early_damp", "7750"),
            ("late_damp", "7000"),
            ("low_boost", "40"),
            ("boost_freq", "500"),
            ("in_low_cut", "198"),
        ],
        indent=indent,
    )


def build_dragonfly_hall_warm_vst(indent: str = "      ") -> str:
    """Warm Hall (K37 35 ms pre-delay uyumlu): Dry=0%, Early=25%, Late=65%, Size=28m, Delay=35ms, Decay=2.2s, LowCut=198Hz."""
    return _build_dpf_vst3(
        '<VST "VST3: Dragonfly Hall Reverb (Michael Willis and Rob vd Berg)" DragonflyHallReverb.vst3 0 "" 1474796383{445046206173636C3172666400000000} ""',
        "5f9be757ee5eedfe02000000010000000000000002000000000000000200000001000000000000000200000000000000",
        "Small Clear Hall",
        [
            ("dry_level", "0"),
            ("early_level", "25"),
            ("late_level", "65"),
            ("size", "28"),
            ("width", "95"),
            ("delay", "35"),
            ("diffuse", "88"),
            ("low_cut", "198"),
            ("low_xo", "500"),
            ("low_mult", "1.15"),
            ("high_cut", "7600"),
            ("high_xo", "5500"),
            ("high_mult", "0.5"),
            ("spin", "2.6"),
            ("wander", "15"),
            ("decay", "2.2"),
            ("early_send", "20"),
            ("modulation", "12"),
        ],
        indent=indent,
    )


def build_chowtape_master_clean_vst(indent: str = "    ") -> str:
    """Master-yalnız çok hafif temiz bant sıcaklığı (hiss/noise/deg/chew/wow/flutter = 0.0, drywet=20%, drive=0.16, sat=0.14)."""
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?> '
        '<state version="2.11.4"><Parameters>'
        '<PARAM id="chew_onoff" value="0.0"/><PARAM id="chew_depth" value="0.0"/>'
        '<PARAM id="chew_freq" value="0.0"/><PARAM id="chew_var" value="0.0"/>'
        '<PARAM id="deg_onoff" value="0.0"/><PARAM id="deg_amt" value="0.0"/>'
        '<PARAM id="deg_depth" value="0.0"/><PARAM id="deg_var" value="0.0"/><PARAM id="deg_env" value="0.0"/>'
        '<PARAM id="flutter_onoff" value="0.0"/><PARAM id="depth" value="0.0"/>'
        '<PARAM id="wow_depth" value="0.0"/><PARAM id="wow_rate" value="0.25"/><PARAM id="rate" value="0.3"/>'
        '<PARAM id="loss_onoff" value="0.0"/><PARAM id="comp_onoff" value="0.0"/>'
        '<PARAM id="hyst_onoff" value="1.0"/><PARAM id="drive" value="0.160"/><PARAM id="sat" value="0.140"/>'
        '<PARAM id="width" value="0.5"/><PARAM id="mode" value="2"/><PARAM id="drywet" value="20.0"/>'
        '<PARAM id="ingain" value="0.0"/><PARAM id="outgain" value="0.0"/>'
        '<PARAM id="h_bass" value="0.0"/><PARAM id="h_treble" value="0.0"/>'
        '<PARAM id="speed" value="15.0"/><PARAM id="spacing" value="0.000001"/>'
        '<PARAM id="thick" value="0.000001"/><PARAM id="gap" value="0.000001"/>'
        '<PARAM id="preset" value="0"/><PARAM id="os" value="1"/>'
        '<PARAM id="os_factor" value="1.0"/><PARAM id="os_mode" value="0.0"/>'
        '<PARAM id="os_render_factor" value="1.0"/><PARAM id="os_render_mode" value="0.0"/>'
        '<PARAM id="os_render_like_realtime" value="1.0"/><PARAM id="mix_group" value="0.0"/>'
        '<properties><plugin is_stereo="1"/></properties></Parameters></state>'
    ).encode("utf-8")
    juce_tail = (
        b"\x00" * 9
        + b"JUCEPrivateData\x00\x01\x01Bypass\x00\x01\x01\x03\x00\x1d\x00\x00\x00\x00\x00\x00\x00JUCEPrivateData\x00"
    )
    body_payload = b"VC2!" + struct.pack("<I", len(xml) + 1) + xml + juce_tail
    raw = struct.pack("<II", len(body_payload), 1) + body_payload + b"\x00" * 8
    hdr = (
        bytes.fromhex("35d6030bee5eedfe02000000010000000000000002000000000000000200000001000000000000000200000000000000")
        + struct.pack("<I", len(raw))
        + bytes.fromhex("01000000ffff0000")
    )
    hdr_b64 = base64.b64encode(hdr).decode("ascii")
    raw_b64 = base64.b64encode(raw).decode("ascii")
    lines = [raw_b64[i : i + 128] for i in range(0, len(raw_b64), 128)]
    body = f"\n{indent}".join([hdr_b64, *lines, "AAAAAAAA"])
    return (
        f'{indent}<VST "VST3: CHOWTapeModel (chowdsp)" CHOWTapeModel.vst3 0 "" '
        f'184800821{{ABCDEF019182FAEB43686F774A646F78}} ""\n{indent}{body}\n{indent}>'
    )


def build_track_v4(
    name: str,
    color: int,
    isbus: tuple[int, int] = (0, 0),
    vol: float = 1.0,
    nchan: int = 2,
    muted: int = 0,
    fx_blocks: list[str] | None = None,
    aux_recvs: list[tuple[int, float, int, int]] | None = None,
) -> str:
    """REAPER <TRACK> bloğu üretir.
    aux_recvs: [(src_track_idx, gain_lin, muted_flag, dst_ch_offset), ...]
      dst_ch_offset: 0 = ch1-2 (normal stereo), 2 = ch3-4 (K39 sidechain girişi)
    """
    tid = deterministic_guid_v4(name)
    parts = [
        "  <TRACK",
        f'    NAME "{name}"',
        f"    PEAKCOL {color}",
        f"    VOLPAN {vol:.6f} 0.0000 -1 -1 1",
        f"    MUTESOLO {muted} 0 0",
        "    IPHASE 0",
        f"    ISBUS {isbus[0]} {isbus[1]}",
        "    BUSCOMP 0 0 0 0 0",
        "    SHOWINMIX 1 0.6667 0.5 1 0.5 -1 -1 -1",
        "    SEL 0",
        "    REC 0 0 1 0 0 0 0 0",
        f"    NCHAN {nchan}",
        f"    FX {1 if fx_blocks else 0}",
        f"    TRACKID {tid}",
    ]
    for src_idx, gain, mflag, dst_ch in aux_recvs or []:
        parts.append(f"    AUXRECV {src_idx} 0 {gain:.6f} 0.000000 {mflag} 0 0 0 {dst_ch} -1:U 0 -1 ''")
    if fx_blocks:
        parts.append("    <FXCHAIN")
        parts.append("      WNDRECT 0 0 0 0")
        parts.append("      SHOW 0")
        parts.append("      LASTSEL 0")
        parts.append("      DOCKED 0")
        parts.append("      BYPASS 0 0 0")
        for fb in fx_blocks:
            parts.append(fb)
            parts.append("      WAK 0 0")
        parts.append("    >")
    parts.append("  >")
    return "\n".join(parts)


def build_base_rpp_v4(bpm: float = 86.0, time_sig: tuple[int, int] = (4, 4), sr: int = 44100) -> str:
    """Cozy Organic v4 proje şablonu RPP metnini deterministik üretir."""
    c_pad = bbr.rgb_to_reaper_col(140, 115, 205)
    c_bass = bbr.rgb_to_reaper_col(75, 130, 195)
    c_keys = bbr.rgb_to_reaper_col(220, 175, 85)
    c_lead = bbr.rgb_to_reaper_col(95, 175, 120)
    c_ret = bbr.rgb_to_reaper_col(130, 145, 160)
    c_cos = bbr.rgb_to_reaper_col(115, 95, 185)

    # Master zinciri bileşenleri
    master_ms_eq = bbr.build_reaeq_vst(
        [(4, 1, 180.0, 1.0, 1.414), (4, 1, 180.0, 1.0, 1.414)],
        in_pins=(0, 2),
        out_pins=(0, 2),
        indent="    ",
    )
    master_hpf_eq = bbr.build_reaeq_vst(
        [(4, 1, 26.0, 1.0, 1.414)],
        in_pins=(1, 2),
        out_pins=(1, 2),
        indent="    ",
    )
    master_chow = build_chowtape_master_clean_vst(indent="    ")
    master_limit = REALIMIT_M1DBTP_VST.replace("      ", "    ")

    # Stem otobüs EQ'ları (sabit 3.6 kHz sert kesimi YOK; temiz HPF 65-75 Hz + TDR Nova 2-5 kHz yumuşak dinamik kontrol)
    pluck_keys_hpf = bbr.build_reaeq_vst([(4, 1, 68.0, 1.0, 1.414)], in_pins=(1, 2), out_pins=(1, 2))
    lead_ens_hpf = bbr.build_reaeq_vst([(4, 1, 72.0, 1.0, 1.414)], in_pins=(1, 2), out_pins=(1, 2))

    # Reverb dönüş HPF'leri
    room_hpf = bbr.build_reaeq_vst([(4, 1, 220.0, 1.0, 1.414)], in_pins=(1, 2), out_pins=(1, 2))
    hall_hpf = bbr.build_reaeq_vst([(4, 1, 240.0, 1.0, 1.414)], in_pins=(1, 2), out_pins=(1, 2))
    cosmic_hpf = bbr.build_reaeq_vst([(4, 1, 260.0, 1.0, 1.414)], in_pins=(1, 2), out_pins=(1, 2))

    # Sabit 0-tabanlı iz haritası (AUXRECV indeksleri için):
    #   0: Atmosphere_Pad (folder, -9.0 dB)
    #      1: Analog Pad
    #      2: Cosmic Texture (end)
    #   3: Bass_Rhythm (folder, -9.0 dB)
    #      4: Sub Bass
    #      5: Finger Bass
    #      6: Brush Drums
    #      7: Organic Percussion (end)
    #   8: Pluck_Keys (folder, -9.0 dB) [ReaEQ 68 Hz HPF -> TDR Nova 3.2 kHz dyn]
    #      9: Felt Piano
    #     10: Rhodes
    #     11: Acoustic Guitar
    #     12: Harp
    #     13: Marimba
    #     14: Celesta (end)
    #  15: Lead_Ensemble (folder, -9.0 dB) [ReaEQ 72 Hz HPF -> TDR Nova 3.4 kHz dyn]
    #     16: Flute
    #     17: Alto Flute
    #     18: Clarinet
    #     19: Oboe
    #     20: Ocarina
    #     21: Violin
    #     22: Cello
    #     23: French Horn
    #     24: Choir (end)
    #  25: Return: Organic Room   (DragonflyRoomReverb)
    #  26: Return: Warm Hall      (NCHAN 4, DragonflyHallReverb K37 + ReaComp K39 ch3-4 sidechain ducking)
    #  27: Return: Cosmic Space   (opsiyonel, 01 & 12 için: ValhallaSupermassive, varsayılan muted)
    tracks = [
        # 1) Atmosphere_Pad (-9.0 dB)
        build_track_v4("Atmosphere_Pad", c_pad, isbus=(1, 1), vol=STEM_HEADROOM_LIN),
        build_track_v4("Analog Pad", c_pad),
        build_track_v4("Cosmic Texture", c_pad, isbus=(2, -1)),
        # 2) Bass_Rhythm (-9.0 dB)
        build_track_v4("Bass_Rhythm", c_bass, isbus=(1, 1), vol=STEM_HEADROOM_LIN),
        build_track_v4("Sub Bass", c_bass),
        build_track_v4("Finger Bass", c_bass),
        build_track_v4("Brush Drums", c_bass),
        build_track_v4("Organic Percussion", c_bass, isbus=(2, -1)),
        # 3) Pluck_Keys (-9.0 dB, 68 Hz HPF + TDR Nova dinamik 3.2 kHz, CHOWTapeModel YOK)
        build_track_v4(
            "Pluck_Keys",
            c_keys,
            isbus=(1, 1),
            vol=STEM_HEADROOM_LIN,
            fx_blocks=[pluck_keys_hpf, TDR_NOVA_PLUCK_KEYS_VST],
        ),
        build_track_v4("Felt Piano", c_keys),
        build_track_v4("Rhodes", c_keys),
        build_track_v4("Acoustic Guitar", c_keys),
        build_track_v4("Harp", c_keys),
        build_track_v4("Marimba", c_keys),
        build_track_v4("Celesta", c_keys, isbus=(2, -1)),
        # 4) Lead_Ensemble (-9.0 dB, 72 Hz HPF + TDR Nova dinamik 3.4 kHz, CHOWTapeModel YOK)
        build_track_v4(
            "Lead_Ensemble",
            c_lead,
            isbus=(1, 1),
            vol=STEM_HEADROOM_LIN,
            fx_blocks=[lead_ens_hpf, TDR_NOVA_LEAD_ENSEMBLE_VST],
        ),
        build_track_v4("Flute", c_lead),
        build_track_v4("Alto Flute", c_lead),
        build_track_v4("Clarinet", c_lead),
        build_track_v4("Oboe", c_lead),
        build_track_v4("Ocarina", c_lead),
        build_track_v4("Violin", c_lead),
        build_track_v4("Cello", c_lead),
        build_track_v4("French Horn", c_lead),
        build_track_v4("Choir", c_lead, isbus=(2, -1)),
        # 5) Return: Organic Room (DragonflyRoomReverb — kısa/samimi)
        build_track_v4(
            "Return: Organic Room",
            c_ret,
            fx_blocks=[room_hpf, build_dragonfly_room_organic_vst()],
            aux_recvs=[
                (8, 0.177828, 1, 0),   # Pluck_Keys -> Room (-15 dB, mute=1)
                (15, 0.141254, 1, 0),  # Lead_Ensemble -> Room (-17 dB, mute=1)
                (3, 0.100000, 1, 0),   # Bass_Rhythm -> Room (-20 dB, mute=1)
            ],
        ),
        # 6) Return: Warm Hall (DragonflyHallReverb K37 35ms pre-delay + K39 ReaComp ch3-4 sidechain ducking)
        build_track_v4(
            "Return: Warm Hall",
            c_ret,
            nchan=4,
            fx_blocks=[hall_hpf, build_dragonfly_hall_warm_vst(), REACOMP_K39_SIDECHAIN_VST],
            aux_recvs=[
                (8, 0.125893, 1, 0),   # Pluck_Keys -> Hall ch1-2 (-18 dB, mute=1)
                (15, 0.158489, 1, 0),  # Lead_Ensemble -> Hall ch1-2 (-16 dB, mute=1)
                (0, 0.177828, 1, 0),   # Atmosphere_Pad -> Hall ch1-2 (-15 dB, mute=1)
                (15, 1.000000, 0, 2),  # Lead_Ensemble -> Hall ch3-4 (K39 yan zincir tetikleyici, aktif!)
                (8, 0.707946, 1, 2),   # Pluck_Keys -> Hall ch3-4 (opsiyonel yan zincir, mute=1)
            ],
        ),
        # 7) Return: Cosmic Space (ValhallaSupermassive — opsiyonel, 01 & 12 kozmik parçalar için, varsayılan muted)
        build_track_v4(
            "Return: Cosmic Space",
            c_cos,
            muted=1,
            fx_blocks=[cosmic_hpf, VALHALLA_COSMIC_SPACE_VST],
            aux_recvs=[
                (0, 0.251189, 1, 0),   # Atmosphere_Pad -> Cosmic (-12 dB, mute=1)
                (8, 0.125893, 1, 0),   # Pluck_Keys -> Cosmic (-18 dB, mute=1)
                (15, 0.141254, 1, 0),  # Lead_Ensemble -> Cosmic (-17 dB, mute=1)
            ],
        ),
    ]

    bar_s = 60.0 / bpm * (4.0 * time_sig[0] / time_sig[1])
    markers = [
        f'  MARKER 1 {0 * bar_s:.6f} "A_Intro" 0 0 1 R',
        f'  MARKER 2 {16 * bar_s:.6f} "B_Gelisme" 0 0 1 R',
        f'  MARKER 3 {32 * bar_s:.6f} "C_Doruk" 0 0 1 R',
        f'  MARKER 4 {48 * bar_s:.6f} "D_Cozulme" 0 0 1 R',
    ]

    notes = "\n".join(
        [
            "    |Cozy Organic v4 Proje Şablonu — Organik Botanik-Kozmik Cozy (REAPER 7.86)",
            "    |4 STEM OTOBÜSÜ (-9.0 dB pre-master headroom): Atmosphere_Pad, Bass_Rhythm, Pluck_Keys, Lead_Ensemble. Pasif olanlar dışa aktarılmaz.",
            "    |REVERB MİMARİSİ: Return: Organic Room (DragonflyRoomReverb) + Return: Warm Hall (DragonflyHallReverb K37 35ms pre-delay + K39 ReaComp ch3-4 ducking) + opsiyonel Return: Cosmic Space (ValhallaSupermassive, 01 & 12).",
            "    |OTOBÜS TONU: Pluck_Keys (68 Hz HPF + TDR Nova 3.2 kHz dinamik) & Lead_Ensemble (72 Hz HPF + TDR Nova 3.4 kHz dinamik) — sabit 3.6 kHz sert kesim ve çoklu CHOWTapeModel kaldırıldı.",
            "    |MASTER ZİNCİRİ: K38 (KanakaMSEncoder1 -> ReaEQ Side 2x180 Hz 24 dB/okt HPF -> KanakaMS5) -> ReaEQ (26 Hz HPF) -> hafif temiz CHOWTapeModel (hiss/deg/chew=0) -> TDR Kotelnikov (şeffaf glue) -> ReaLimit (-1.0 dBTP True Peak).",
            "    |DITHER & PDC: Ara renderlarda RENDER_DITHER 0; CHOWTapeModel os_render_like_realtime=1; REAPER PDC otomatik telafi eder.",
        ]
    )

    return f'''<REAPER_PROJECT 0.1 "7.86/win64" 1732750000
  <NOTES 0 2
{notes}
  >
  RIPPLE 0
  GROUPOVERRIDE 0 0 0
  AUTOXFADE 129
  ENVATTACH 3
  MIXERUIFLAGS 11 48
  PEAKGAIN 1
  FEEDBACK 0
  PANLAW 1
  PROJOFFS 0 0 0
  MAXPROJLEN 0 600
  GRID 3199 8 1 8 1 0 0 0
  TIMEMODE 1 5 -1 30 0 0 -1
  PANMODE 3
  CURSOR 0
  ZOOM 100 0 0
  VZOOMEX 6 0
  LOOP 0
  RECORD_PATH "" ""
  RENDER_FILE ""
  RENDER_PATTERN "$project"
  RENDER_FMT 0 2 {sr}
  RENDER_1X 0
  RENDER_RANGE 1 0 0 18 1000
  RENDER_RESAMPLE 3 0 1
  RENDER_ADDTOPROJ 0
  RENDER_STEMS 0
  RENDER_DITHER 0
  TIMELOCKMODE 1
  TEMPOENVLOCKMODE 1
  ITEMMIX 1
  SAMPLERATE {sr} 0 0
  <RENDER_CFG
    ZXZhdwAQAAAA
  >
  TEMPO {bpm:.4f} {time_sig[0]} {time_sig[1]}
  PLAYRATE 1 0 0.25 4
  MASTERAUTOMODE 0
  MASTER_NCH 2 2
  MASTER_VOLUME 1.000000 0 -1 -1 1
  MASTER_PANMODE 3
  MASTER_FX 1
  MASTER_SEL 0
  <MASTERFXLIST
    WNDRECT 0 0 0 0
    SHOW 0
    LASTSEL 0
    DOCKED 0
    BYPASS 0 0 0
    <JS utility/KanakaMSEncoder1 ""
      - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    >
    WAK 0 0
{master_ms_eq}
    WAK 0 0
    <JS utility/KanakaMS5 ""
      0 0 0 - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    >
    WAK 0 0
{master_hpf_eq}
    WAK 0 0
{master_chow}
    WAK 0 0
{TDR_KOTELNIKOV_MASTER_VST}
    WAK 0 0
{master_limit}
    WAK 0 0
  >
{chr(10).join(markers)}
  <TEMPOENVEX
    EGUID {deterministic_guid_v4("TEMPOENVEX")}
    ACT 1 -1
    VIS 1 0 1
    LANEHEIGHT 0 0
    ARM 0
    DEFSHAPE 1 -1 -1
    PT 0.000000 {bpm:.6f} 1
  >
{chr(10).join(tracks)}
>
'''


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--bpm", type=float, default=86.0)
    ap.add_argument("--sr", type=int, default=44100)
    a = ap.parse_args()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = build_base_rpp_v4(bpm=a.bpm, sr=a.sr)
    out.write_text(text, encoding="utf-8")
    print(f"v4 RPP şablonu yazıldı: {out} ({len(text)} bayt, BPM={a.bpm}, SR={a.sr})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

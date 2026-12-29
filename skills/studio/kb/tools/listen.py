#!/usr/bin/env python3
"""'Kulak + göz' paketi: bir WAV için ölçüm + özellik kartı + görsel; bir MIDI için midi_view metni.
Ajan çıktıları OKUR ve karta 'gorsel_kanit' olarak 1-3 cümle gözlem yazar. (Ajan sesi duymaz; temsilleri okur.
Son hakem kullanıcının kulağıdır.)

  python listen.py render.wav --bpm 92 --out renders/t01/        # measure + card + PNG
  python listen.py demo.mid --out renders/t01/
Eksik kütüphane (librosa/matplotlib) varsa o adım ATLANIR ve rapora yazılır; sessizce geçmez."""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import os
import subprocess
import sys
from pathlib import Path

T = Path(__file__).resolve().parent


def run(cmd, label):
    r = subprocess.run([sys.executable, *map(str, cmd)], capture_output=True, text=True,
                       encoding='utf-8', errors='replace', env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    status = "OK" if r.returncode == 0 else f"ATLANDI/HATA ({r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.stdout.strip()[-120:]})"
    print(f"[{label}] {status}")
    if r.stdout.strip():
        print(r.stdout.strip())
    return r.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--out", required=True)
    ap.add_argument("--bpm", type=float)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    f = Path(a.file)
    stem = f.stem
    if f.suffix.lower() in (".mid", ".midi"):
        run([T / "midi_view.py", f, "--out", out / f"{stem}_midi_view.txt"], "midi_view")
        run([T / "lint_midi.py", f, "--json", out / f"{stem}_lint.json"], "lint")
    else:
        m = [T / "measure.py", f, "--json", out / f"{stem}_measure.json"] + (["--bpm", a.bpm] if a.bpm else [])
        run(m, "measure")
        run([T / "analyze_reference.py", f, "--own", "--out", out / f"{stem}_card.json"], "özellik kartı (librosa)")
        run([T / "visualize.py", f, "--out", out / f"{stem}_view.png"] + (["--bpm", a.bpm] if a.bpm else []), "görsel (librosa+matplotlib)")
    print(f"\nÇıktılar: {out}")


if __name__ == "__main__":
    main()

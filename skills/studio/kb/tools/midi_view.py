#!/usr/bin/env python3
"""MIDI'yi ajana METİN olarak gösterir ("müziği görsün"): iz özeti, ölçü başı yoğunluk/akor tahmini,
zamanlama sapması (insanlaştırma kanıtı), tempo/ölçü haritası ve ASCII piyano rulosu. Bağımlılıksız.

  python midi_view.py parca.mid                       # özet + ölçü başı akor/yoğunluk
  python midi_view.py parca.mid --roll Piano --bars 1-4
  python midi_view.py parca.mid --out renders/t01/midi_view.txt
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from midiio import read_midi  # noqa: E402

PC = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def name(p):
    return f"{PC[p % 12]}{p // 12 - 1}"


def bar_starts(mf, end_tick):
    sigs = sorted(mf.time_sigs) or [(0, 4, 4)]
    starts, t, i = [], 0, 0
    while t <= end_tick:
        while i + 1 < len(sigs) and sigs[i + 1][0] <= t:
            i += 1
        starts.append((t, sigs[i][1], sigs[i][2]))
        t += int(mf.ppq * 4 * sigs[i][1] / sigs[i][2])
    return starts


def chord_guess(pcs):
    if len(pcs) < 2:
        return "-" if not pcs else PC[next(iter(pcs))]
    best, score = "?", 0
    for root in range(12):
        for q, iv in (("", {0, 4, 7}), ("m", {0, 3, 7}), ("sus2", {0, 2, 7}), ("sus4", {0, 5, 7}),
                      ("maj7", {0, 4, 7, 11}), ("m7", {0, 3, 7, 10}), ("7", {0, 4, 7, 10})):
            have = {(p - root) % 12 for p in pcs}
            s = len(have & iv) - 0.5 * len(have - iv) - 0.3 * len(iv - have)
            if s > score:
                best, score = PC[root] + q, s
    return best if score >= 1.5 else "~" + "".join(PC[p] for p in sorted(pcs))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("midi")
    ap.add_argument("--roll", help="ASCII piyano rulosu için iz adı (kısmi eşleşme)")
    ap.add_argument("--bars", default="1-8", help="ruloda ölçü aralığı, ör. 1-4")
    ap.add_argument("--max-bars", type=int, default=64, help="ölçü tablosu üst sınırı")
    ap.add_argument("--out")
    a = ap.parse_args()
    mf = read_midi(a.midi)
    L = []
    if not mf.notes:
        print("Dosyada nota yok")
        return
    end = max(n.end for n in mf.notes)
    bars = bar_starts(mf, end)
    tempos = sorted(mf.tempos) or [(0, 500000)]
    L.append(f"DOSYA {Path(a.midi).name} · ppq {mf.ppq} · {len(mf.notes)} nota · ~{len(bars)} ölçü · "
             f"süre ≈ {sum(mf.ticks_to_ms(1, 0) for _ in [0]) * 0 + mf.ticks_to_ms(end, 0) / 1000:.0f} sn (ilk tempoya göre)")
    L.append("TEMPO: " + ", ".join(f"@{t}: {60_000_000 / us:.1f} BPM" for t, us in tempos[:8]) +
             (" …" if len(tempos) > 8 else ""))
    L.append("ÖLÇÜ: " + ", ".join(f"@{t}: {n}/{d}" for t, n, d in (sorted(mf.time_sigs) or [(0, 4, 4)])[:8]))
    L.append("")
    L.append("İZLER")
    grid = mf.ppq // 4
    for ti, nm in enumerate(mf.track_names):
        ns = [n for n in mf.notes if n.track == ti]
        if not ns:
            continue
        vel = [n.velocity for n in ns]
        dev = [(n.start + grid // 2) % grid - grid // 2 for n in ns]
        dev_ms = [mf.ticks_to_ms(d, n.start) for d, n in zip(dev, ns)]
        poly = 0
        act = []
        for n in ns:
            act = [m for m in act if m.end > n.start] + [n]
            poly = max(poly, len(act))
        L.append(f"  [{ti}] {nm:18} nota={len(ns):4}  aralık {name(min(n.pitch for n in ns))}-{name(max(n.pitch for n in ns))}  "
                 f"vel μ={statistics.mean(vel):.0f} σ={statistics.pstdev(vel):.1f}  maks.eşzamanlı={poly}  "
                 f"grid sapması μ={statistics.mean(dev_ms):+.1f} ms σ={statistics.pstdev(dev_ms):.1f} ms")
    L.append("")
    L.append("ÖLÇÜ BAŞI (nota sayısı · akor tahmini · aktif izler)")
    for bi, (t0, num, den) in enumerate(bars[:a.max_bars]):
        t1 = t0 + int(mf.ppq * 4 * num / den)
        inb = [n for n in mf.notes if t0 <= n.start < t1]
        pcs = {n.pitch % 12 for n in inb}
        low = [n.pitch % 12 for n in inb if n.pitch < 55]
        ch = chord_guess(pcs)
        tracks = sorted({mf.track_names[n.track] for n in inb})
        L.append(f"  {bi + 1:3} ({num}/{den}) {len(inb):3} nota  {ch:10} bas~{PC[min(low)] if low else '-':3} {', '.join(tracks)}")
    if len(bars) > a.max_bars:
        L.append(f"  … {len(bars) - a.max_bars} ölçü daha (--max-bars)")
    if a.roll:
        lo_b, hi_b = (int(x) for x in a.bars.split("-"))
        cand = [i for i, nm in enumerate(mf.track_names) if a.roll.lower() in nm.lower()]
        if not cand:
            L.append(f"\nRULO: '{a.roll}' ile eşleşen iz yok")
        else:
            ti = cand[0]
            t0 = bars[lo_b - 1][0]
            t1 = bars[min(hi_b, len(bars)) - 1][0] + int(mf.ppq * 4 * bars[min(hi_b, len(bars)) - 1][1] / bars[min(hi_b, len(bars)) - 1][2])
            ns = [n for n in mf.notes if n.track == ti and n.end > t0 and n.start < t1]
            L.append(f"\nRULO [{mf.track_names[ti]}] ölçü {lo_b}-{hi_b}  (1 sütun = 1/16 nota; █ başlangıç, ─ devam; satır başı: perde)")
            if ns:
                step = mf.ppq // 4
                cols = max((t1 - t0) // step, 1)
                for p in range(max(n.pitch for n in ns), min(n.pitch for n in ns) - 1, -1):
                    row = [" "] * cols
                    for n in (x for x in ns if x.pitch == p):
                        c0 = max((n.start - t0) // step, 0)
                        c1 = min(max((n.end - t0 + step - 1) // step, c0 + 1), cols)
                        for c in range(c0, c1):
                            row[c] = "─"
                        if 0 <= (n.start - t0) // step < cols:
                            row[(n.start - t0) // step] = "█"
                    if any(ch != " " for ch in row):
                        L.append(f"  {name(p):4}|{''.join(row)}")
    text = "\n".join(L)
    print(text)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

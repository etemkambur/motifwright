#!/usr/bin/env python3
"""Elle yazılmış notaları (JSON) MIDI'ye çevirir: gerçek tema, karşı ezgi, üçten fazla iz için.
Writes a hand-written score (JSON) to MIDI: for a real theme, a counter-melody, more than three tracks.

  python tools/nota_yaz.py renders/parca/parca_nota.json --out renders/parca/parca_v2.mid

{"tempo": 84, "olcu": "3/4", "izler": [
  {"ad": "Piano Melody", "velocity": 60, "notalar": "A4:1 D5:2 | C5:1.5 Bb4:.5 A4:1 | v=70 G4:2 -:1"},
  {"ad": "Strings",      "velocity": 42, "notalar": "D4+F4+A4:3 | % | ~:3", "ifade": [[1, 50], [3, 90]]},
  {"ad": "Piano Left",   "pedal": true,  "notalar": "-:1 F3+A3:2 | % | %"}]}

İngilizce anahtarlar da olur / English keys also work: meter, tracks, name, notes, expression.
  A4:1.5   perde:vuruş, vuruş = ölçünün paydası (6/8'de sekizlik) / pitch:beats, beat = the meter's lower number (C4 = MIDI 60)
  D4+F4:3  akor / chord          -:1  sus / rest             ~:2  önceki notayı uzat / hold the previous note
  A4:1@80  tek nota velocity     v=70 buradan sonrası        %    önceki ölçüyü tekrarla / repeat the previous bar
  |        ölçü çizgisi; her ölçünün süresi denetlenir / bar line; the length of every bar is checked
  ifade    [[ölçü, 0-127], ...] CC11 eğrisi / CC11 curve     pedal  her ölçüde CC64 / CC64 in every bar
  legato   notanın çalınan payı 0-1, varsayılan 0.97 / sounding part of each note, default 0.97
  cc       {"91": 0} baştan sabit değer / fixed value from the start (91 yankı / reverb)
  program  0-127 General MIDI çalgısı / instrument (0 piyano / piano, 42 çello / cello, 48 yaylı / strings)
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from midiio import write_midi  # noqa: E402

PPQ = 480
NOTE_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
PITCH_RE = re.compile(r"^([A-Ga-g])([#b♯♭]*)(-?\d+)$")
TOKEN_RE = re.compile(r"^([^:@]+):([0-9./]+)(?:@(\d+))?$")
DRUMS = ("drum", "davul", "perc", "kick", "snare", "hihat", "hi-hat", "cymbal")


class NotaHatasi(ValueError):
    """Yazım hatası; iz ve ölçü numarasını söyler / notation error with track and bar number."""


def pitch(text: str) -> int:
    m = PITCH_RE.match(text)
    if not m:
        raise NotaHatasi(f"perde okunamadı / cannot read pitch: '{text}'")
    p = NOTE_PC[m[1].upper()] + sum(1 if c in "#♯" else -1 for c in m[2]) + 12 * (int(m[3]) + 1)
    if not 0 <= p <= 127:
        raise NotaHatasi(f"perde MIDI aralığı dışında / pitch outside MIDI range: '{text}'")
    return p


def _keys(d: dict, allowed: str, where: str) -> None:
    bad = sorted(set(d) - set(allowed.split()))
    if bad:
        raise NotaHatasi(f"{where}: bilinmeyen anahtar / unknown key: {', '.join(bad)}")


def _get(d: dict, tr: str, en: str, default=None):
    return d.get(tr, d.get(en, default))


def _vel(v) -> int:
    v = int(v)
    if not 1 <= v <= 127:
        raise NotaHatasi(f"velocity 1-127 olmalı / must be 1-127: {v}")
    return v


def parse_track(text: str, bar_beats: Fraction, beat_ticks: int, vel: int, legato: float, name: str = ""):
    """Notaları ve ölçü sayısını döndürür / returns ([(start, dur, pitch, vel)], bars)."""
    parts = text.strip().split("|")
    if parts and not parts[-1].strip():
        parts = parts[:-1]
    held: list[list] = []          # [başlangıç, süre, perdeler, velocity], süreler vuruş / in beats
    prev = None
    for bar, raw in enumerate(parts, 1):
        where = f"[{name}] ölçü / bar {bar}: "
        toks = raw.split()
        if toks == ["%"]:
            if prev is None:
                raise NotaHatasi(where + "ilk ölçü % olamaz / the first bar cannot be %")
            toks = prev
        prev = toks
        pos = Fraction(0)
        for tok in toks:
            try:
                if tok.startswith("v="):
                    vel = _vel(tok[2:])
                    continue
                m = TOKEN_RE.match(tok)
                if not m:
                    raise NotaHatasi(f"okunamadı / cannot read: '{tok}'")
                beats = Fraction(m[2])
                if beats <= 0:
                    raise NotaHatasi(f"süre sıfırdan büyük olmalı / length must be above zero: '{tok}'")
                start = (bar - 1) * bar_beats + pos
                if m[1] == "~":
                    if not held or held[-1][0] + held[-1][1] != start:
                        raise NotaHatasi("~ öncesinde nota yok / no note right before ~")
                    held[-1][1] += beats
                elif m[1] != "-":
                    held.append([start, beats, sorted({pitch(p) for p in m[1].split("+")}), _vel(m[3] or vel)])
                pos += beats
            except (NotaHatasi, ValueError, ZeroDivisionError) as e:
                raise NotaHatasi(where + str(e)) from None
        if pos != bar_beats:
            raise NotaHatasi(where + f"{float(pos):g} vuruş, {float(bar_beats):g} olmalı / "
                                     f"{float(pos):g} beats, expected {float(bar_beats):g}")
    notes = [(round(s * beat_ticks), max(1, int(d * beat_ticks * Fraction(str(legato)))), p, v)
             for s, d, ps, v in held for p in ps]
    return notes, len(parts)


def build(score: dict):
    """(izler, tempo, (pay, payda), ölçü sayısı) / (tracks, tempo, meter, bars)."""
    _keys(score, "tempo olcu meter izler tracks ad title", "JSON")
    try:
        num, den = (int(x) for x in str(_get(score, "olcu", "meter", "4/4")).split("/"))
    except ValueError:
        raise NotaHatasi("ölçü '3/4' gibi yazılır / write the meter like '3/4'") from None
    if num < 1 or den not in (1, 2, 4, 8, 16):
        raise NotaHatasi("ölçü paydası 1, 2, 4, 8, 16 olabilir / lower number must be 1, 2, 4, 8 or 16")
    beat, bar_ticks = PPQ * 4 // den, PPQ * 4 * num // den
    src = _get(score, "izler", "tracks") or []
    if not src:
        raise NotaHatasi("iz yok / no tracks")
    free = [c for c in range(16) if c != 9]
    tracks, lengths = [], {}
    for i, t in enumerate(src, 1):
        name = str(_get(t, "ad", "name", f"Track {i}"))
        _keys(t, "ad name notalar notes velocity legato pedal ifade expression cc program", f"[{name}]")
        legato = float(t.get("legato", 0.97))
        if not 0 < legato <= 1:
            raise NotaHatasi(f"[{name}] legato 0-1 olmalı / must be 0-1")
        notes, bars = parse_track(str(_get(t, "notalar", "notes", "")), Fraction(num), beat,
                                  _vel(t.get("velocity", 64)), legato, name)
        lengths[name if name not in lengths else f"{name} #{i}"] = bars
        cc = []
        if t.get("pedal"):
            for b in range(bars):
                cc += [(b * bar_ticks + 20, 64, 127), ((b + 1) * bar_ticks - 30, 64, 0)]
        curve = sorted((float(b), int(v)) for b, v in (_get(t, "ifade", "expression") or []))
        if any(not 1 <= b <= bars + 1 or not 0 <= v <= 127 for b, v in curve):
            raise NotaHatasi(f"[{name}] ifade: ölçü 1-{bars + 1}, değer 0-127 / expression: bar 1-{bars + 1}, value 0-127")
        fixed = {int(k): int(v) for k, v in (t.get("cc") or {}).items()}
        prog = t.get("program")
        if any(not 0 <= x <= 127 for x in [*fixed, *fixed.values(), int(prog or 0)]):
            raise NotaHatasi(f"[{name}] cc ve program 0-127 / cc and program must be 0-127")
        cc += [(0, k, v) for k, v in fixed.items()]
        for (b0, v0), (b1, v1) in zip(curve, curve[1:]):
            n = max(1, abs(v1 - v0))
            cc += [(round((b0 - 1 + (b1 - b0) * k / n) * bar_ticks), 11, round(v0 + (v1 - v0) * k / n)) for k in range(n)]
        if curve:
            cc.append((round((curve[-1][0] - 1) * bar_ticks), 11, curve[-1][1]))
        if any(w in name.lower() for w in DRUMS):
            ch = 9
        elif free:
            ch = free.pop(0)
        else:
            raise NotaHatasi("en çok 15 ezgili iz / at most 15 pitched tracks")
        tracks.append({"name": name, "channel": ch, "notes": notes, "cc": cc,
                       "program": None if prog is None else int(prog)})
    if len(set(lengths.values())) > 1:
        raise NotaHatasi("izlerin ölçü sayısı farklı / tracks differ in bars: "
                         + ", ".join(f"{k}={v}" for k, v in lengths.items()))
    tempo = float(score.get("tempo", 120))
    if tempo <= 0:
        raise NotaHatasi("tempo sıfırdan büyük olmalı / must be above zero")
    return tracks, tempo, (num, den), max(lengths.values())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("score", help="nota JSON'u / score JSON")
    ap.add_argument("--out", required=True, help="yazılacak .mid / output .mid")
    a = ap.parse_args()
    try:
        tracks, tempo, meter, bars = build(json.loads(Path(a.score).read_text(encoding="utf-8")))
    except (NotaHatasi, json.JSONDecodeError) as e:
        print(f"HATA / ERROR: {e}", file=sys.stderr)
        return 1
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_midi(out, tracks, ppq=PPQ, tempo_bpm=tempo, time_sig=meter)
    sec = bars * meter[0] * 4 / meter[1] * 60 / tempo
    print(f"MIDI yazıldı / written: {out} | {len(tracks)} iz/tracks, {bars} ölçü/bars, {sec:.1f} s, "
          f"{sum(len(t['notes']) for t in tracks)} nota/notes")
    return 0


if __name__ == "__main__":
    sys.exit(main())

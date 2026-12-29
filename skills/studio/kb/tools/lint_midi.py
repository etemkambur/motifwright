#!/usr/bin/env python3
"""MIDI müzik-teorisi ve çalınabilirlik linter'ı (deterministik, bağımlılıksız).

Kullanım:
  python lint_midi.py parca.mid --key "C minor" [--stage raw|humanized] [--strict] [--json out.json]

Çıkış kodu: 0 = hata yok (uyarı olabilir), 1 = en az bir HATA var.
Ajan kuralı: ses render edilmeden ÖNCE bu linter hatasız geçmelidir.
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from midiio import read_midi  # noqa: E402

# (anahtar kelimeler, alt, üst) — ilk eşleşen kazanır; iz adında geçen kelimeye göre.
# Değerler MIDI notası; uç sınırlar pratik (çalınabilir) sınırlardır. Güvenilirlik: teorik.
RANGES = [
    (("contrabass", "kontrbas", "double bass", "doublebass"), 28, 67),
    (("violin", "keman"), 55, 103),
    (("viola",), 48, 91),
    (("cello", "çello"), 36, 84),
    (("piccolo",), 74, 108),
    (("flute", "flüt"), 60, 96),
    (("oboe", "obua"), 58, 91),
    (("clarinet", "klarnet"), 50, 94),
    (("bassoon", "fagot"), 34, 75),
    (("horn", "korno"), 34, 77),
    (("trumpet", "trompet"), 55, 82),
    (("trombone", "trombon"), 40, 72),
    (("tuba",), 28, 58),
    (("harp", "arp"), 24, 103),
    (("marimba",), 45, 96),
    (("piano", "piyano"), 21, 108),
    (("sub",), 24, 60),
    (("bass", "bas"), 28, 67),
]
DRUM_WORDS = ("drum", "davul", "perc", "perkus", "kick", "snare", "hat", "fx")
MELODY_ROLE_WORDS = ("melody", "melodi", "lead")
CEILING_EXEMPT_WORDS = ("chords", "chord", "akor", "pad", "bass", "bas", "pulse", "nabiz", "nabız")

SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10, 11],   # doğal + harmonik 7. derece
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "locrian": [0, 1, 3, 5, 6, 8, 10],
}
NOTE_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def parse_key(s: str):
    tok = s.replace("♯", "#").replace("♭", "b").split()
    root = NOTE_PC[tok[0][0].upper()]
    for ch in tok[0][1:]:
        root += 1 if ch == "#" else -1 if ch == "b" else 0
    mode = tok[1].lower() if len(tok) > 1 else "major"
    if mode not in SCALES:
        raise SystemExit(f"Bilinmeyen mod: {mode}. Seçenekler: {', '.join(SCALES)}")
    return {(root + i) % 12 for i in SCALES[mode]}


def load_instrument_cards(folder):
    """instruments/*.yaml içinde sayısal 'aralik_pratik' ve 'anahtar_kelimeler' varsa listeye ekler (kart önceliklidir)."""
    try:
        import yaml
    except ImportError:
        return []
    out = []
    for f in sorted(Path(folder).glob("*.yaml")):
        if f.name.startswith("_"):
            continue
        try:
            d = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except Exception:
            continue
        r, kw = d.get("aralik_pratik"), d.get("anahtar_kelimeler")
        if isinstance(r, list) and len(r) == 2 and all(isinstance(x, int) for x in r) and kw:
            out.append((tuple(str(k).lower() for k in kw), r[0], r[1]))
    return out


EXTRA_RANGES: list = []


def classify(name: str):
    n = name.lower()
    for words, lo, hi in EXTRA_RANGES + RANGES:
        if any(w in n for w in words):
            return words[0], lo, hi
    return None


def is_drum(name: str) -> bool:
    n = name.lower()
    return any(w in n for w in DRUM_WORDS)


def is_melody_ceiling_track(name: str) -> bool:
    """v2 iz adlandırma kuralı: '* Melody' tavan kontrolüne tabidir;
    '* Chords', '* Pad', '* Bass', '* Pulse' muaftır."""
    tokens = [t for t in name.lower().replace("_", " ").replace("-", " ").split() if t]
    if any(t in CEILING_EXEMPT_WORDS for t in tokens):
        return False
    return any(t in MELODY_ROLE_WORDS for t in tokens)


def check_melody_ceiling(mf, rep, max_pitch: int):
    if not max_pitch or max_pitch <= 0:
        return
    for tr, name in enumerate(mf.track_names):
        if is_drum(name) or not is_melody_ceiling_track(name):
            continue
        bad = [n for n in mf.notes if n.track == tr and n.pitch > max_pitch]
        if bad:
            ex = bad[0]
            rep.add("ERROR", "MELODY_CEILING",
                    f"[{name}] melodi üst sınırı (MIDI {max_pitch}) aşıldı: "
                    f"{len(bad)} nota; ilk: pitch {ex.pitch} @ {bar_beat(mf, ex.start)}",
                    track=name, count=len(bad), max_pitch=max_pitch)


def _bar_ticks_at(mf, tick=0):
    num, den = 4, 4
    for t, n, d in sorted(mf.time_sigs):
        if t <= tick:
            num, den = n, d
    return max(1, int(round(mf.ppq * 4 * num / den)))


def check_lead_activity(mf, rep, max_activity: float, strict: bool = False):
    """FM#17: Ana melodi (Melody/Lead) kanalının toplam parça süresindeki aktiflik oranı > eşik ise LEAD_OVERUSE."""
    if not max_activity or max_activity <= 0 or not mf.notes:
        return
    min_start = min(n.start for n in mf.notes)
    max_end = max(n.end for n in mf.notes)
    total_span = max_end - min_start
    if total_span < 4 * mf.ppq:
        return
    merge_gap = mf.ppq // 2  # Yarım vuruştan kısa artikülasyon boşlukları cümle içi akış sayılır
    for tr, name in enumerate(mf.track_names):
        if is_drum(name) or not is_melody_ceiling_track(name):
            continue
        notes = sorted((n for n in mf.notes if n.track == tr), key=lambda n: n.start)
        if len(notes) < 8:
            continue
        spans = []
        for n in notes:
            if not spans or n.start > spans[-1][1] + merge_gap:
                spans.append([n.start, n.end])
            else:
                spans[-1][1] = max(spans[-1][1], n.end)
        active_ticks = sum(max(0, b - a) for a, b in spans)
        ratio = active_ticks / float(total_span)
        if ratio > max_activity:
            level = "ERROR" if strict else "WARN"
            rep.add(
                level,
                "LEAD_OVERUSE",
                f"[{name}] başrol aktiflik oranı %{100 * ratio:.1f} > %{100 * max_activity:.0f} "
                f"(FM#17: nefessiz başrol; soru-cevap veya dinlenme boşluğu aç)",
                track=name,
                activity_ratio=round(ratio, 3),
                max_activity=max_activity,
            )


def check_repetitive_loop(mf, rep, max_repeat_bars: int = 16):
    """Aynı ritmik/arpej kalıbının tek kanalda kesintisiz > max_repeat_bars ölçü birebir dönmesini yakalar."""
    if not max_repeat_bars or max_repeat_bars <= 0 or not mf.notes:
        return
    bar_ticks = _bar_ticks_at(mf, 0)
    grid = max(1, mf.ppq // 4)
    for tr, name in enumerate(mf.track_names):
        if is_drum(name):
            continue
        notes = [n for n in mf.notes if n.track == tr]
        if len(notes) < 16:
            continue
        by_bar = defaultdict(list)
        for n in notes:
            b = n.start // bar_ticks
            slot = int(round((n.start % bar_ticks) / grid))
            by_bar[b].append((slot, n.pitch))
        if len(by_bar) <= max_repeat_bars:
            continue
        b_min, b_max = min(by_bar), max(by_bar)
        sigs = [tuple(sorted(by_bar.get(b, []))) for b in range(b_min, b_max + 1)]
        worst_run = 0
        worst_cycle = 0
        for cycle in (1, 2, 4):
            if len(sigs) <= cycle:
                continue
            run = cycle
            for i in range(cycle, len(sigs)):
                if sigs[i] and sigs[i] == sigs[i - cycle]:
                    run += 1
                    if run > worst_run:
                        worst_run = run
                        worst_cycle = cycle
                else:
                    run = cycle
        if worst_run > max_repeat_bars:
            rep.add(
                "WARN",
                "REPETITIVE_LOOP",
                f"[{name}] {worst_cycle} ölçülük kalıp {worst_run} ölçü kesintisiz birebir tekrarlanıyor "
                f"(eşik <= {max_repeat_bars} ölçü; varyasyon/nefes ekle)",
                track=name,
                repeat_bars=worst_run,
                cycle_bars=worst_cycle,
            )


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, code, msg, **extra):
        self.items.append({"level": level, "code": code, "msg": msg, **extra})

    def count(self, level):
        return sum(1 for i in self.items if i["level"] == level)


def bar_beat(mf, tick):
    ppq = mf.ppq
    num = 4
    for t, n, _d in sorted(mf.time_sigs):
        if t <= tick:
            num = n
    beat = tick // ppq
    return f"ölçü~{beat // num + 1}.{beat % num + 1}"


def check_range(mf, rep):
    for tr, name in enumerate(mf.track_names):
        cls = classify(name)
        if not cls:
            continue
        label, lo, hi = cls
        bad = [n for n in mf.notes if n.track == tr and not lo <= n.pitch <= hi]
        if bad:
            ex = bad[0]
            rep.add("ERROR", "RANGE",
                    f"[{name}] {label} aralığı ({lo}-{hi}) dışında {len(bad)} nota; "
                    f"ilk: pitch {ex.pitch} @ {bar_beat(mf, ex.start)}",
                    track=name, count=len(bad))


def check_piano_span(mf, rep):
    win = mf.ppq // 8
    for tr, name in enumerate(mf.track_names):
        if not any(w in name.lower() for w in ("piano", "piyano", "harp", "arp")):
            continue
        notes = sorted((n for n in mf.notes if n.track == tr), key=lambda n: n.start)
        i, bad = 0, []
        while i < len(notes):
            j = i
            while j + 1 < len(notes) and notes[j + 1].start - notes[i].start <= win:
                j += 1
            pitches = sorted({n.pitch for n in notes[i:j + 1]})
            if len(pitches) > 10:
                bad.append((notes[i].start, f"{len(pitches)} eşzamanlı nota (>10 parmak)"))
            elif len(pitches) > 1:
                gaps = [(pitches[k + 1] - pitches[k], k) for k in range(len(pitches) - 1)]
                _, split = max(gaps)
                lh, rh = pitches[:split + 1], pitches[split + 1:]
                for hand, pl in (("sol", lh), ("sağ", rh)):
                    if len(pl) > 1 and pl[-1] - pl[0] > 16:
                        bad.append((notes[i].start, f"{hand} el açıklığı {pl[-1] - pl[0]} yarım ses (>16)"))
            i = j + 1
        if bad:
            rep.add("ERROR", "PIANO_SPAN",
                    f"[{name}] çalınamaz {len(bad)} yerde; ilk: {bad[0][1]} @ {bar_beat(mf, bad[0][0])}",
                    track=name, count=len(bad))


def check_fast_repeats(mf, rep, min_ms):
    for tr, name in enumerate(mf.track_names):
        if is_drum(name):
            continue
        last = {}
        bad = 0
        first = None
        for n in (x for x in mf.notes if x.track == tr):
            if n.pitch in last:
                gap_ms = mf.ticks_to_ms(n.start - last[n.pitch], n.start)
                if 0 < gap_ms < min_ms:
                    bad += 1
                    first = first or n.start
            last[n.pitch] = n.start
        if bad:
            rep.add("WARN", "FAST_REPEAT",
                    f"[{name}] aynı perde {min_ms:.0f} ms'den hızlı {bad} kez tekrarlanıyor "
                    f"(ilk @ {bar_beat(mf, first)}); örnek bankası makineli tüfek gibi çalar",
                    track=name, count=bad)


def check_key(mf, rep, pcs, threshold):
    total, out = 0, 0
    per_track = defaultdict(lambda: [0, 0])
    for n in mf.notes:
        if is_drum(mf.track_names[n.track]):
            continue
        total += 1
        per_track[n.track][0] += 1
        if n.pitch % 12 not in pcs:
            out += 1
            per_track[n.track][1] += 1
    if total and out / total > threshold:
        worst = max(per_track.items(), key=lambda kv: kv[1][1] / max(kv[1][0], 1))
        rep.add("WARN", "OUT_OF_KEY",
                f"Notaların %{100 * out / total:.1f}'i tonalite dışı (eşik %{100 * threshold:.0f}). "
                f"Bilinçli kromatizm ise (Kural 24 vb.) bunu intent dosyasında işaretle. "
                f"En çok: [{mf.track_names[worst[0]]}]",
                ratio=out / total)


def voice_at(mf, tr, tick, lowest):
    cand = [n for n in mf.notes if n.track == tr and n.start <= tick < n.end]
    if not cand:
        return None
    return min(n.pitch for n in cand) if lowest else max(n.pitch for n in cand)


def check_parallels(mf, rep, strict):
    names = mf.track_names
    cand = [t for t in range(len(names)) if not is_drum(names[t])
            and any(n.track == t for n in mf.notes)]
    if len(cand) < 2:
        return
    end = max(n.end for n in mf.notes)
    beats = range(0, end, mf.ppq)
    flagged = defaultdict(list)
    targets = {7, 0} if strict else {7}
    for ai in range(len(cand)):
        for bi in range(ai + 1, len(cand)):
            a, b = cand[ai], cand[bi]
            la = "bass" in names[a].lower() or "bas" in names[a].lower()
            lb = "bass" in names[b].lower() or "bas" in names[b].lower()
            prev = None
            for t in beats:
                pa, pb = voice_at(mf, a, t, la), voice_at(mf, b, t, lb)
                if pa is None or pb is None:
                    prev = None
                    continue
                if prev and pa != prev[0] and pb != prev[1]:
                    da, db = pa - prev[0], pb - prev[1]
                    ic_prev, ic_now = abs(prev[0] - prev[1]) % 12, abs(pa - pb) % 12
                    if da * db > 0 and ic_prev == ic_now and ic_now in targets:
                        flagged[(a, b)].append(t)
                prev = (pa, pb)
    for (a, b), ticks in flagged.items():
        kind = "beşli/oktav" if strict else "beşli"
        rep.add("WARN", "PARALLEL",
                f"[{names[a]}] ↔ [{names[b]}] arasında {len(ticks)} paralel {kind}; "
                f"ilk @ {bar_beat(mf, ticks[0])}. Bilinçli stil tercihi değilse voice-leading'i düzelt",
                count=len(ticks))


def check_clash(mf, rep):
    """Güçlü vuruşta ezgi, altındaki bir sesle yarım ses (ya da katı) çatışıyor mu? --clash ile açılır."""
    lead = {t for t, n in enumerate(mf.track_names) if is_melody_ceiling_track(n) and not is_drum(n)}
    other = [n for n in mf.notes if n.track not in lead and not is_drum(mf.track_names[n.track])]
    hits = []
    for m in sorted((n for n in mf.notes if n.track in lead), key=lambda n: n.start):
        beat = _bar_ticks_at(mf, m.start) // max(1, num_at(mf, m.start))
        if m.start % beat > beat // 8 and m.end - m.start < beat:
            continue                                        # vuruş arası kısa nota: geçit sayılır
        for o in other:
            lap = min(m.end, o.end) - max(m.start, o.start)
            if (m.pitch - o.pitch) % 12 in (1, 11) and lap >= beat // 2:
                hits.append((max(m.start, o.start), m.pitch, mf.track_names[o.track], o.pitch))
    for tick, a, name, b in hits[:20]:
        rep.add("INFO", "CLASH", f"ezgi {a} ile [{name}] {b} yarım ses çatışıyor @ {bar_beat(mf, tick)}; bilinçli değilse düzelt")


def num_at(mf, tick):
    return next((n for t, n, _ in sorted(mf.time_sigs, reverse=True) if t <= tick), 4)


def check_leaps(mf, rep):
    for tr, name in enumerate(mf.track_names):
        if is_drum(name):
            continue
        notes = sorted((n for n in mf.notes if n.track == tr), key=lambda n: n.start)
        if len(notes) < 12:
            continue
        starts = [n.start for n in notes]
        if len(set(starts)) < len(starts) * 0.9:      # çok sesli iz: melodik sıçrama anlamsız
            continue
        leaps = sum(1 for a, b in zip(notes, notes[1:]) if abs(b.pitch - a.pitch) > 12)
        ratio = leaps / (len(notes) - 1)
        if ratio > 0.10:
            rep.add("WARN", "LEAPS",
                    f"[{name}] hareketlerin %{100 * ratio:.0f}'i oktavdan büyük sıçrama; "
                    f"çizgi kopuk duyulabilir", ratio=ratio)


def check_low_crowding(mf, rep):
    ev = [n for n in mf.notes if n.pitch < 55 and not is_drum(mf.track_names[n.track])]
    ev.sort(key=lambda n: n.start)
    active, bad = [], []
    for n in ev:
        active = [m for m in active if m.end > n.start]
        active.append(n)
        ps = [m.pitch for m in active]
        if len(ps) >= 3 and max(ps) - min(ps) <= 7:
            bad.append(n.start)
    if bad:
        rep.add("WARN", "LOW_MUD",
                f"{len(bad)} noktada 3+ nota 55'in altında ve ≤ 5'li aralıkta (çamurlaşma riski); "
                f"ilk @ {bar_beat(mf, bad[0])}", count=len(bad))


def check_human(mf, rep, stage):
    for tr, name in enumerate(mf.track_names):
        notes = [n for n in mf.notes if n.track == tr]
        if len(notes) < 16 or is_drum(name):
            continue
        vels = [n.velocity for n in notes]
        if statistics.pstdev(vels) < 3:
            rep.add("WARN", "FLAT_VELOCITY",
                    f"[{name}] velocity neredeyse sabit (σ={statistics.pstdev(vels):.1f}); "
                    f"FAILURE_MODES: 'düz dinamik'", track=name)
        if stage == "humanized":
            grid = mf.ppq // 4
            on = sum(1 for n in notes if n.start % grid == 0)
            if on / len(notes) > 0.98:
                rep.add("WARN", "TOO_QUANTIZED",
                        f"[{name}] notaların %{100 * on / len(notes):.0f}'i 1/16 gride tam oturuyor; "
                        f"'insanlaştırma' aşaması uygulanmamış görünüyor", track=name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("midi")
    ap.add_argument("--key", help='ör. "C minor", "F# dorian"')
    ap.add_argument("--stage", choices=["raw", "humanized"], default="raw")
    ap.add_argument("--strict", action="store_true", help="paralel oktavları da işaretle; LEAD_OVERUSE uyarısını hata say")
    ap.add_argument("--clash", action="store_true", help="ezgi ile öteki izler arasındaki yarım ses çatışmalarını listele (bilgi; hata saymaz)")
    ap.add_argument("--min-repeat-ms", type=float, default=60.0)
    ap.add_argument("--key-threshold", type=float, default=0.08)
    ap.add_argument("--melody-ceiling", type=int, default=79,
                    help="yalnızca '* Melody'/'* Lead' izleri için üst MIDI nota tavanı (v4 sakin=79 G5, ışıltılı/doruk=84 C6; 0=kapalı). '* Chords'/'* Pad'/'* Bass'/'* Pulse' muaftır.")
    ap.add_argument("--max-lead-activity", type=float, default=0.65,
                    help="FM#17: Melody/Lead kanalının azami aktiflik oranı (varsayılan 0.65; 0=kapalı)")
    ap.add_argument("--max-repeat-bars", type=int, default=16,
                    help="tek kanalda birebir tekrar eden kalıp üst ölçüsü (varsayılan 16; 0=kapalı)")
    ap.add_argument("--json", help="raporu JSON olarak yaz")
    ap.add_argument("--instruments", default=str(Path(__file__).resolve().parents[1] / "instruments"),
                    help="enstrüman kartları klasörü (aralik_pratik burada varsa yerleşik tabloyu geçersiz kılar)")
    args = ap.parse_args()
    EXTRA_RANGES[:] = load_instrument_cards(args.instruments)

    mf = read_midi(args.midi)
    rep = Report()
    if not mf.notes:
        rep.add("ERROR", "EMPTY", "Dosyada nota yok")
    else:
        check_range(mf, rep)
        check_melody_ceiling(mf, rep, args.melody_ceiling)
        check_lead_activity(mf, rep, args.max_lead_activity, strict=args.strict)
        check_repetitive_loop(mf, rep, args.max_repeat_bars)
        check_piano_span(mf, rep)
        check_fast_repeats(mf, rep, args.min_repeat_ms)
        if args.key:
            check_key(mf, rep, parse_key(args.key), args.key_threshold)
        check_parallels(mf, rep, args.strict)
        check_leaps(mf, rep)
        if args.clash:
            check_clash(mf, rep)
        check_low_crowding(mf, rep)
        check_human(mf, rep, args.stage)

    for it in rep.items:
        print(f"{it['level']:5} {it['code']:14} {it['msg']}")
    if mf.notes and not any(is_melody_ceiling_track(n) for n in mf.track_names):
        print("NOT: adında Melody/Lead geçen iz yok; melodi tavanı ve başrol denetimi yapılmadı")
    print(f"\nÖZET: {rep.count('ERROR')} hata, {rep.count('WARN')} uyarı, {len(mf.notes)} nota, "
          f"{len(mf.track_names)} iz")
    if args.json:
        Path(args.json).write_text(json.dumps(
            {"errors": rep.count("ERROR"), "warnings": rep.count("WARN"), "items": rep.items},
            ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(1 if rep.count("ERROR") else 0)


if __name__ == "__main__":
    main()

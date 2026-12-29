#!/usr/bin/env python3
"""Ölçülebilir melodi metrikleri (Faz 1.1 / Cilt 7): kontur eğrisi, aralık histogramı,
tekrar/varyasyon oranı, post-skip ters dönüş (gap-fill) ve cümle uzunluğu analizi.
Bağımlılıksız (yalnızca standart kütüphane + tools/midiio.py).

Kullanım:
  python tools/melody_metrics.py parca.mid [--track Piano] [--rest-beats 0.5] [--json out.json]
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_midi import is_drum  # noqa: E402
from midiio import MidiFile, Note, read_midi  # noqa: E402


def _shannon_entropy(counts: Counter) -> float:
    total = sum(counts.values())
    if total <= 0:
        return 0.0
    h = 0.0
    for c in counts.values():
        if c > 0:
            p = c / total
            h -= p * math.log2(p)
    return h


def _extract_melody_line(notes: list[Note]) -> list[Note]:
    """Eşzamanlı notalarda (akorlarda) en üst sesi (skyline) seçerek tek sesli melodi çizgisi çıkarır."""
    if not notes:
        return []
    ordered = sorted(notes, key=lambda n: (n.start, -n.pitch))
    line: list[Note] = []
    for n in ordered:
        if line and n.start == line[-1].start:
            # Aynı başlangıç anındaki alt sesleri atla (en üst ses zaten ilk sırada)
            continue
        line.append(n)
    return line


def select_melody_track(mf: MidiFile, track_query: str | None = None) -> tuple[int, str, list[Note]]:
    """Analiz edilecek melodi izini seçer. İsim verilmezse en yüksek ortalama perdeli
    (davul olmayan) melodik izi seçer."""
    candidates: list[tuple[int, str, list[Note]]] = []
    for ti, nm in enumerate(mf.track_names):
        if is_drum(nm):
            continue
        ns = [n for n in mf.notes if n.track == ti]
        if ns:
            candidates.append((ti, nm, ns))
    if not candidates:
        return -1, "", []

    if track_query is not None:
        if track_query.isdigit():
            idx = int(track_query)
            for ti, nm, ns in candidates:
                if ti == idx:
                    return ti, nm, ns
        q = track_query.lower()
        for ti, nm, ns in candidates:
            if q in nm.lower():
                return ti, nm, ns
        raise ValueError(f"'{track_query}' ile eşleşen melodik iz bulunamadı.")

    # Otomatik seçim: önce adında melody/melodi/lead/flute/violin/oboe/piano geçen, yoksa en yüksek ortalama perde
    priority_words = ("melod", "lead", "flute", "flüt", "violin", "keman", "oboe", "obua", "clarinet", "klarnet", "sinus", "synth")
    for ti, nm, ns in candidates:
        if any(w in nm.lower() for w in priority_words):
            return ti, nm, ns
    return max(candidates, key=lambda item: statistics.mean(n.pitch for n in item[2]))


def classify_huron_contour(pitches: list[int], tol: float = 0.5) -> str:
    """Huron (1996) 9 sınıflı küresel kontur sınıflaması (başlangıç, orta ortalama, bitiş)."""
    if len(pitches) < 3:
        if len(pitches) < 2:
            return "horizontal"
        d = pitches[-1] - pitches[0]
        return "ascending" if d > tol else "descending" if d < -tol else "horizontal"
    first = float(pitches[0])
    last = float(pitches[-1])
    mid = statistics.mean(pitches[1:-1])

    def _dir(a: float, b: float) -> str:
        if b - a > tol:
            return "U"
        if a - b > tol:
            return "D"
        return "H"

    mapping = {
        ("U", "D"): "convex_arch",
        ("D", "U"): "concave_inverted_arch",
        ("U", "U"): "ascending",
        ("D", "D"): "descending",
        ("H", "H"): "horizontal",
        ("U", "H"): "ascending_horizontal",
        ("H", "U"): "horizontal_ascending",
        ("D", "H"): "descending_horizontal",
        ("H", "D"): "horizontal_descending",
    }
    return mapping[(_dir(first, mid), _dir(mid, last))]


def _ngram_repetition(seq: list, n: int) -> float:
    if len(seq) < n + 1:
        return 0.0
    grams = [tuple(seq[i:i + n]) for i in range(len(seq) - n + 1)]
    return 1.0 - (len(set(grams)) / len(grams))


def segment_phrases(line: list[Note], ppq: int, rest_beats: float = 0.5) -> list[list[Note]]:
    """Es (boşluk) temelli cümle bölütleme. İki ardışık nota arasındaki boşluk >= rest_beats ise
    yeni cümle başlatır."""
    if not line:
        return []
    rest_ticks = int(round(rest_beats * ppq))
    phrases: list[list[Note]] = [[line[0]]]
    for prev, cur in zip(line, line[1:]):
        gap = cur.start - prev.end
        if gap >= rest_ticks:
            phrases.append([cur])
        else:
            phrases[-1].append(cur)
    return phrases


def analyze_melody_notes(
    notes: list[Note],
    ppq: int = 480,
    time_sig: tuple[int, int] = (4, 4),
    rest_beats: float = 0.5,
) -> dict:
    """Nota listesi üzerinde nicel melodi metriklerini hesaplar."""
    line = _extract_melody_line(notes)
    if not line:
        return {
            "note_count": 0,
            "warnings": ["EMPTY: analiz edilecek nota yok"],
            "reliability": "ölçüldü",
        }

    pitches = [n.pitch for n in line]
    intervals = [b - a for a, b in zip(pitches, pitches[1:])]
    abs_intervals = [abs(iv) for iv in intervals]
    n_iv = len(intervals)

    # 1) Kontur eğrisi
    contour_dirs = ["U" if iv > 0 else "D" if iv < 0 else "S" for iv in intervals]
    nonzero_dirs = [d for d in contour_dirs if d != "S"]
    dir_changes = sum(1 for a, b in zip(nonzero_dirs, nonzero_dirs[1:]) if a != b)
    dir_change_rate = dir_changes / max(len(nonzero_dirs) - 1, 1) if len(nonzero_dirs) > 1 else 0.0

    max_p = max(pitches)
    min_p = min(pitches)
    climax_indices = [i for i, p in enumerate(pitches) if p == max_p]
    climax_pos_ratio = climax_indices[0] / max(len(pitches) - 1, 1)

    contour_curve = [round((p - min_p) / max(max_p - min_p, 1), 3) for p in pitches]
    huron_class = classify_huron_contour(pitches)
    contour_entropy = _shannon_entropy(Counter(contour_dirs))

    # 2) Aralık histogramı ve hareket sınıfları
    directed_hist = {str(k): v for k, v in sorted(Counter(intervals).items())}
    abs_hist = {str(k): v for k, v in sorted(Counter(abs_intervals).items())}
    unison_n = sum(1 for a in abs_intervals if a == 0)
    step_n = sum(1 for a in abs_intervals if 1 <= a <= 2)
    skip_n = sum(1 for a in abs_intervals if 3 <= a <= 4)
    leap_n = sum(1 for a in abs_intervals if a >= 5)
    large_leap_n = sum(1 for a in abs_intervals if a > 12)

    denom = max(n_iv, 1)
    unison_ratio = unison_n / denom
    stepwise_ratio = step_n / denom
    skip_ratio = skip_n / denom
    leap_ratio = leap_n / denom
    large_leap_ratio = large_leap_n / denom

    # Huron post-skip reversal (sıçrama >= 5 yarım ses sonrası zıt yönlü telafi oranı)
    leaps_followed = 0
    reversals = 0
    for a, b in zip(intervals, intervals[1:]):
        if abs(a) >= 5:
            leaps_followed += 1
            if (a > 0 and b < 0) or (a < 0 and b > 0):
                reversals += 1
    post_skip_reversal = (reversals / leaps_followed) if leaps_followed > 0 else None

    interval_entropy = _shannon_entropy(Counter(intervals))
    pc_entropy = _shannon_entropy(Counter(p % 12 for p in pitches))

    # 3) Tekrar / varyasyon oranı
    rhythm_bins = [round((n.end - n.start) / ppq * 4) / 4.0 for n in line]
    iv_rep_3 = _ngram_repetition(intervals, 3)
    iv_rep_4 = _ngram_repetition(intervals, 4)
    rhy_rep_3 = _ngram_repetition(rhythm_bins, 3)

    # 4) Cümle uzunluğu
    bar_beats = 4.0 * time_sig[0] / time_sig[1]
    phrases = segment_phrases(line, ppq, rest_beats=rest_beats)
    phrase_beats = [round((ph[-1].end - ph[0].start) / ppq, 3) for ph in phrases]
    phrase_bars = [round(b / bar_beats, 3) for b in phrase_beats]
    phrase_note_counts = [len(ph) for ph in phrases]

    total_span = max(line[-1].end - line[0].start, 1)
    sounding = 0
    cur_end = line[0].start
    for n in line:
        s = max(n.start, cur_end)
        if n.end > s:
            sounding += n.end - s
            cur_end = n.end
    rest_ratio = max(0.0, 1.0 - sounding / total_span)

    # 5) FAILURE_MODES #12 (düz kontur / yönsüz savrulma) uyarıları
    warnings: list[str] = []
    if len(pitches) >= 8 and (max_p - min_p) < 5:
        warnings.append(f"FLAT_CONTOUR: melodi aralığı yalnızca {max_p - min_p} yarım ses (<5)")
    if len(pitches) >= 12 and unison_ratio > 0.50:
        warnings.append(f"EXCESS_REPEATED_PITCH: aynı perde tekrarı %{100 * unison_ratio:.1f} (>%50)")
    if n_iv >= 10 and leap_ratio > 0.45:
        warnings.append(f"DISJUNCT_LINE: 4'lü ve üstü sıçrama oranı %{100 * leap_ratio:.1f} (>%45)")
    if len(intervals) >= 16 and iv_rep_3 == 0.0:
        warnings.append("NO_MOTIF_REPETITION: 3-aralıklı n-gram tekrarı %0 (motif tutarlılığı zayıf)")
    if len(intervals) >= 16 and iv_rep_3 > 0.85:
        warnings.append(f"OVER_REPETITIVE: 3-aralıklı n-gram tekrarı %{100 * iv_rep_3:.1f} (>%85, mekanik döngü)")
    if rest_ratio < 0.03 and len(line) >= 24:
        warnings.append(f"NO_BREATHING_SPACE: sessizlik oranı %{100 * rest_ratio:.1f} (<%3, cümle nefesi yok)")

    return {
        "note_count": len(line),
        "pitch_min": min_p,
        "pitch_max": max_p,
        "range_semitones": max_p - min_p,
        "contour": {
            "huron_class": huron_class,
            "direction_sequence": "".join(contour_dirs),
            "direction_change_rate": round(dir_change_rate, 4),
            "contour_entropy_bits": round(contour_entropy, 4),
            "climax_pitch": max_p,
            "climax_pos_ratio": round(climax_pos_ratio, 4),
            "climax_count": len(climax_indices),
            "normalized_curve_sample": contour_curve[:64],
        },
        "intervals": {
            "count": n_iv,
            "directed_histogram": directed_hist,
            "abs_histogram": abs_hist,
            "mean_abs_semitones": round(statistics.mean(abs_intervals), 4) if abs_intervals else 0.0,
            "std_abs_semitones": round(statistics.pstdev(abs_intervals), 4) if len(abs_intervals) > 1 else 0.0,
            "unison_ratio": round(unison_ratio, 4),
            "stepwise_ratio": round(stepwise_ratio, 4),
            "skip_ratio": round(skip_ratio, 4),
            "leap_ratio": round(leap_ratio, 4),
            "large_leap_ratio": round(large_leap_ratio, 4),
            "interval_entropy_bits": round(interval_entropy, 4),
            "pitch_class_entropy_bits": round(pc_entropy, 4),
            "post_skip_reversal_ratio": round(post_skip_reversal, 4) if post_skip_reversal is not None else None,
        },
        "repetition": {
            "repeated_note_ratio": round(unison_ratio, 4),
            "interval_3gram_repetition": round(iv_rep_3, 4),
            "interval_4gram_repetition": round(iv_rep_4, 4),
            "rhythm_3gram_repetition": round(rhy_rep_3, 4),
        },
        "phrases": {
            "count": len(phrases),
            "rest_threshold_beats": rest_beats,
            "lengths_beats": phrase_beats,
            "lengths_bars": phrase_bars,
            "note_counts": phrase_note_counts,
            "mean_length_bars": round(statistics.mean(phrase_bars), 3) if phrase_bars else 0.0,
            "rest_ratio": round(rest_ratio, 4),
        },
        "warnings": warnings,
        "reliability": "ölçüldü",
    }


def analyze_midi_file(path: Path | str, track_query: str | None = None, rest_beats: float = 0.5) -> dict:
    mf = read_midi(path)
    ti, name, notes = select_melody_track(mf, track_query=track_query)
    ts = (mf.time_sigs[0][1], mf.time_sigs[0][2]) if mf.time_sigs else (4, 4)
    res = analyze_melody_notes(notes, ppq=mf.ppq, time_sig=ts, rest_beats=rest_beats)
    res["file"] = Path(path).name
    res["track_index"] = ti
    res["track_name"] = name
    res["time_sig"] = f"{ts[0]}/{ts[1]}"
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("midi", help="Analiz edilecek MIDI dosyası")
    ap.add_argument("--track", help="İz adı (kısmi eşleşme) veya iz indeksi")
    ap.add_argument("--rest-beats", type=float, default=0.5, help="Cümle ayracı es eşiği (vuruş, varsayılan 0.5)")
    ap.add_argument("--json", help="Raporu JSON dosyasına yaz")
    a = ap.parse_args()

    rep = analyze_midi_file(a.midi, track_query=a.track, rest_beats=a.rest_beats)
    c = rep.get("contour", {})
    iv = rep.get("intervals", {})
    rp = rep.get("repetition", {})
    ph = rep.get("phrases", {})

    print(
        f"MELODİ [{rep.get('track_name', '-')}] · {rep['note_count']} nota · aralık {rep.get('range_semitones', 0)} y.s. "
        f"({rep.get('pitch_min', '-')}-{rep.get('pitch_max', '-')}) · kontur={c.get('huron_class', '-')}"
    )
    if iv:
        psr = iv["post_skip_reversal_ratio"]
        psr_str = f"%{100 * psr:.0f}" if psr is not None else "yok"
        print(
            f"  Aralık: adım=%{100 * iv['stepwise_ratio']:.1f} · atlama(3-4)=%{100 * iv['skip_ratio']:.1f} · "
            f"sıçrama(≥5)=%{100 * iv['leap_ratio']:.1f} · tekrar=%{100 * iv['unison_ratio']:.1f} · "
            f"ort|iv|={iv['mean_abs_semitones']:.2f} · H(iv)={iv['interval_entropy_bits']:.2f} bit · "
            f"gap-fill={psr_str}"
        )
        print(
            f"  Tekrar/Cümle: 3-gram=%{100 * rp['interval_3gram_repetition']:.1f} · "
            f"ritim-3g=%{100 * rp['rhythm_3gram_repetition']:.1f} · "
            f"cümle={ph['count']} adet (ort {ph['mean_length_bars']:.2f} ölçü) · "
            f"sessizlik=%{100 * ph['rest_ratio']:.1f} · doruk@{100 * c['climax_pos_ratio']:.0f}%"
        )
    for w in rep.get("warnings", []):
        print("  UYARI:", w)
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

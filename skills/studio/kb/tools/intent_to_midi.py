#!/usr/bin/env python3
"""Deterministik niyet (intents/*.json) -> MIDI derleyicisi (Faz 0.9).

Kullanım:
  python intent_to_midi.py intents/t01.json --out renders/t01/t01.mid [--seed 1001] [--skip-validate]

Kapsam (Faz 0):
  - Tempo, ölçü, tonalite ve gerilim eğrisinden bölüm bazlı velocity/yoğunluk
  - Armoni planından akor (voice-leading ve LOW_MUD korumalı) + bas izleri
  - Motif DNA'sından (ritim_iskeleti, aralik_profili, operatorler) melodi yerleşimi
  - Kural kanca kayıt sistemi: register_rule(rule_id, fn) / apply_rule(rule_id, score, params)
  - Tüm rastgelelik yalnızca random.Random(seed) üzerinden (bayt-bayt tekrarlanabilir).
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import random
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import director  # noqa: E402
from lint_midi import NOTE_PC, SCALES, classify, parse_key  # noqa: E402
from midiio import write_midi  # noqa: E402

PPQ = 480

# ---------------------------------------------------------------- Kural kanca kayıt sistemi
RuleFn = Callable[["Score", dict], None]
_RULE_REGISTRY: dict[int, RuleFn] = {}


def register_rule(rule_id: int, fn: RuleFn) -> None:
    """Bir kural uygulayıcısını kayıt tablosuna ekler (Faz 1+ kuralları buradan bağlanır)."""
    _RULE_REGISTRY[int(rule_id)] = fn


def list_registered_rules() -> list[int]:
    return sorted(_RULE_REGISTRY)


def apply_rule(rule_id: int, score: "Score", params: dict | None = None) -> bool:
    """Kayıtlı kuralı skora uygular. Kural henüz kayıtlı değilse False döner (Faz 0 kancası)."""
    fn = _RULE_REGISTRY.get(int(rule_id))
    if fn is None:
        score.unapplied_rules.append(int(rule_id))
        return False
    fn(score, params or {})
    score.applied_rules.append(int(rule_id))
    return True


@dataclass
class Score:
    """Üretim sürecindeki ara nota temsili (kural kancalarının üzerinde çalışacağı yapı)."""

    intent: dict
    seed: int
    rng: random.Random
    ppq: int = PPQ
    tempo_bpm: float = 120.0
    time_sig: tuple[int, int] = (4, 4)
    scale_pcs: set[int] = field(default_factory=set)
    tonic_pc: int = 0
    tracks: dict[str, dict] = field(default_factory=dict)
    tempo_changes: list[tuple[int, float]] = field(default_factory=list)
    applied_rules: list[int] = field(default_factory=list)
    unapplied_rules: list[int] = field(default_factory=list)

    def ensure_track(self, name: str, channel: int | None = None) -> dict:
        if name not in self.tracks:
            ch = channel if channel is not None else (len(self.tracks) % 15)
            if ch == 9:
                ch = 10  # GM davul kanalını melodik izlere atama
            self.tracks[name] = {"name": name, "channel": ch, "notes": [], "cc": []}
        return self.tracks[name]


# ---------------------------------------------------------------- Müzik teorisi yardımcıları
CHORD_INTERVALS = {
    "": [0, 4, 7],
    "maj": [0, 4, 7],
    "m": [0, 3, 7],
    "min": [0, 3, 7],
    "dim": [0, 3, 6],
    "aug": [0, 4, 8],
    "sus2": [0, 2, 7],
    "sus4": [0, 5, 7],
    "5": [0, 7],
    "7": [0, 4, 7, 10],
    "maj7": [0, 4, 7, 11],
    "m7": [0, 3, 7, 10],
    "m9": [0, 3, 7, 10, 14],
    "add9": [0, 4, 7, 14],
    "madd9": [0, 3, 7, 14],
    "dim7": [0, 3, 6, 9],
    "m7b5": [0, 3, 6, 10],
}

CHORD_RE = re.compile(r"^([A-Ga-g])([#b♯♭]?)([a-zA-Z0-9]*)(?:/([A-Ga-g])([#b♯♭]?))?$")


def parse_time_sig(s: str) -> tuple[int, int]:
    parts = str(s).strip().split("/")
    return int(parts[0]), int(parts[1])


def parse_tonic_pc(key_str: str) -> int:
    tok = key_str.replace("♯", "#").replace("♭", "b").split()[0]
    pc = NOTE_PC[tok[0].upper()]
    for ch in tok[1:]:
        pc += 1 if ch == "#" else -1 if ch == "b" else 0
    return pc % 12


def parse_chord(symbol: str) -> tuple[int, list[int], int]:
    """Akor sembolünü (kök_pc, aralıklar, bas_pc) olarak ayrıştırır."""
    m = CHORD_RE.match(symbol.strip())
    if not m:
        return 0, [0, 3, 7], 0
    root = NOTE_PC[m.group(1).upper()]
    acc = m.group(2)
    root = (root + (1 if acc in ("#", "♯") else -1 if acc in ("b", "♭") else 0)) % 12
    qual = m.group(3)
    intervals = CHORD_INTERVALS.get(qual, CHORD_INTERVALS.get(qual.lower(), [0, 4, 7]))
    if m.group(4):
        bass = NOTE_PC[m.group(4).upper()]
        bacc = m.group(5) or ""
        bass = (bass + (1 if bacc in ("#", "♯") else -1 if bacc in ("b", "♭") else 0)) % 12
    else:
        bass = root
    return root, list(intervals), bass


def snap_to_scale(pitch: int, scale_pcs: set[int]) -> int:
    if not scale_pcs or (pitch % 12) in scale_pcs:
        return pitch
    for delta in (1, -1, 2, -2):
        if (pitch + delta) % 12 in scale_pcs:
            return pitch + delta
    return pitch


def clamp_to_track_range(pitch: int, track_name: str, default_lo: int = 36, default_hi: int = 84) -> int:
    cls = classify(track_name)
    lo, hi = (cls[1], cls[2]) if cls else (default_lo, default_hi)
    while pitch < lo:
        pitch += 12
    while pitch > hi:
        pitch -= 12
    return max(lo, min(hi, pitch))


def voice_chord(root_pc: int, intervals: list[int], center_midi: int = 64, prev_voicing: list[int] | None = None) -> list[int]:
    """LOW_MUD (>=57) ve piyano el açıklığı (<=12) güvenli, yakın ses yönlendirmeli 3-4 sesli akor."""
    base_oct = (center_midi // 12) * 12
    # Temel çevrim ve ters çevrim adaylarını üret
    candidates = []
    for oct_shift in (-12, 0, 12):
        notes = [base_oct + oct_shift + root_pc + iv for iv in intervals[:4]]
        for inv in range(len(notes)):
            v = sorted(notes[inv:] + [n + 12 for n in notes[:inv]])
            if v[0] >= 57 and v[-1] <= 84 and (v[-1] - v[0]) <= 14:
                candidates.append(v)
    if not candidates:
        v = sorted([max(57, 60 + root_pc + (iv % 12)) for iv in intervals[:3]])
        return v
    if prev_voicing:
        prev_avg = sum(prev_voicing) / len(prev_voicing)
        return min(candidates, key=lambda v: abs(sum(v) / len(v) - prev_avg) + sum(min(abs(x - y) for y in prev_voicing) for x in v))
    return min(candidates, key=lambda v: abs(sum(v) / len(v) - center_midi))


def transform_motif(intervals: list[int], rhythms: list[float], operator: str | None) -> tuple[list[int], list[float]]:
    iv = list(intervals)
    rh = list(rhythms)
    if operator == "inversion":
        iv = [-x for x in iv]
    elif operator == "retrograde":
        iv = list(reversed(iv))
        rh = list(reversed(rh))
    elif operator == "augmentation":
        rh = [min(4.0, r * 2.0) for r in rh]
    elif operator == "diminution":
        rh = [max(0.25, r * 0.5) for r in rh]
    return iv, rh


# ---------------------------------------------------------------- Ana derleyici
def compile_intent(intent: dict, seed_override: int | None = None) -> Score:
    g = intent["global"]
    seed = int(seed_override if seed_override is not None else intent["seed"])
    rng = random.Random(seed)
    tempo = float(g["tempo_bpm"])
    num, den = parse_time_sig(g["olcu"])
    key_str = g["tonalite"]
    scale_pcs = parse_key(key_str)
    tonic_pc = parse_tonic_pc(key_str)

    score = Score(
        intent=intent,
        seed=seed,
        rng=rng,
        ppq=PPQ,
        tempo_bpm=tempo,
        time_sig=(num, den),
        scale_pcs=scale_pcs,
        tonic_pc=tonic_pc,
        tempo_changes=[(0, tempo)],
    )

    bar_ticks = int(round(PPQ * 4 * num / den))
    sections = sorted(intent["gerilim_egrisi"], key=lambda s: s["olcu_baslangic"])
    harmony_by_sec = {h["bolum"]: h["akorlar"] for h in intent.get("armoni_plani", []) if h.get("akorlar")}
    default_chords = next(iter(harmony_by_sec.values()), [f"{['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'][tonic_pc]}m"])

    # Kadro rollerini çöz
    kadro = intent.get("kadro", [])
    melody_name = next((k["iz"] for k in kadro if k.get("rol") in ("melodi", "lead")), None) or (kadro[0]["iz"] if kadro else "Piano")
    bass_name = next((k["iz"] for k in kadro if k.get("rol") in ("bas", "sub")), None) or "Sub Bass"
    chord_name = next((k["iz"] for k in kadro if k.get("rol") in ("armoni", "akor", "pad", "doku")), None)
    if chord_name is None:
        chord_name = "Strings" if melody_name != "Strings" else "Analog Pad"

    tr_mel = score.ensure_track(melody_name, channel=0)
    tr_chd = score.ensure_track(chord_name, channel=1)
    tr_bas = score.ensure_track(bass_name, channel=2)

    motifs = intent.get("motifler", [])
    prev_voicing = None

    for sec_idx, sec in enumerate(sections):
        b_name = sec["bolum"]
        b_start = int(sec["olcu_baslangic"])
        b_end = int(sec["olcu_bitis"])
        tension = float(sec["gerilim"])  # 0..10
        chords = harmony_by_sec.get(b_name, default_chords)

        # Gerilim eğrisinden taban velocity ve yoğunluk (düz dinamik önlemi: vurgulu + jitter)
        base_vel = int(round(42 + tension * 6.2))  # 42..104
        n_bars = max(1, b_end - b_start + 1)

        for rel_bar in range(n_bars):
            bar_idx = b_start - 1 + rel_bar
            t_bar = bar_idx * bar_ticks
            sym = chords[rel_bar % len(chords)]
            root_pc, intervals, bass_pc = parse_chord(sym)

            # 1) Bas izi (aralık-güvenli, LOW_MUD önlemek için tek sesli)
            bass_pitch = clamp_to_track_range(36 + bass_pc, bass_name, 28, 52)
            # Gerilim yüksekse 2 vuruşta ritmik hareket, düşükse tüm ölçü sustain
            if tension >= 7 and num >= 4:
                step = bar_ticks // 2
                for bi in range(2):
                    vel = max(24, min(122, base_vel + (6 if bi == 0 else -5) + rng.randint(-4, 4)))
                    tr_bas["notes"].append((t_bar + bi * step, int(step * 0.92), bass_pitch, vel))
            else:
                vel = max(22, min(118, base_vel - 4 + rng.randint(-5, 5)))
                tr_bas["notes"].append((t_bar, int(bar_ticks * 0.95), bass_pitch, vel))

            # 2) Akor/armoni izi (voice-leading, LOW_MUD dışı >=57)
            voicing = voice_chord(root_pc, intervals, center_midi=64 if tension < 6 else 67, prev_voicing=prev_voicing)
            prev_voicing = voicing
            chd_hits = 2 if tension >= 6 else 1
            hit_dur = bar_ticks // chd_hits
            for hi in range(chd_hits):
                for vi, p in enumerate(voicing):
                    cp = clamp_to_track_range(p, chord_name, 57, 84)
                    vel = max(20, min(115, base_vel - 10 + (4 if hi == 0 else -4) + vi + rng.randint(-4, 4)))
                    tr_chd["notes"].append((t_bar + hi * hit_dur, int(hit_dur * 0.90), cp, vel))

            # 3) Motif / melodi yerleşimi (düşük gerilimde nefes boşlukları bırakır)
            if motifs:
                m = motifs[sec_idx % len(motifs)]
                ops = [None, *(m.get("operatorler") or [])]
                # Düşük gerilimde her 2 ölçüde 1 cümle (nefes alanı)
                if tension <= 3 and (rel_bar % 2 == 1):
                    continue
                op = ops[(sec_idx + rel_bar // 2) % len(ops)]
                m_iv, m_rh = transform_motif(m.get("aralik_profili", [2, -2, 3]), m.get("ritim_iskeleti", [1.0, 1.0, 2.0]), op)
                # Başlangıç perdesini mevcut akor seslerinden birine oturt (armonik uyum)
                chord_tone_pc = (root_pc + intervals[rel_bar % len(intervals)]) % 12
                cur_pitch = 60 + chord_tone_pc + (12 if tension >= 8 else 0)
                cur_pitch = snap_to_scale(cur_pitch, scale_pcs)
                cur_pitch = clamp_to_track_range(cur_pitch, melody_name, 55, 88)

                cur_tick = t_bar
                bar_end_tick = t_bar + bar_ticks
                n_steps = max(len(m_rh), len(m_iv))
                for si in range(n_steps):
                    dur_beats = m_rh[si % len(m_rh)]
                    dur_ticks = max(PPQ // 4, int(round(dur_beats * PPQ)))
                    if cur_tick >= bar_end_tick:
                        break
                    dur_ticks = min(dur_ticks, bar_end_tick - cur_tick)
                    if si > 0:
                        step_iv = m_iv[(si - 1) % len(m_iv)]
                        # Oktav üstü kopuk sıçramaları yumuşat (lint LEAPS güvenliği)
                        step_iv = max(-7, min(7, step_iv))
                        cur_pitch = snap_to_scale(cur_pitch + step_iv, scale_pcs)
                        cur_pitch = clamp_to_track_range(cur_pitch, melody_name, 55, 88)
                    phrase_accent = 8 if si == 0 else (-4 if si == n_steps - 1 else 0)
                    vel = max(25, min(124, base_vel + 6 + phrase_accent + rng.randint(-6, 6)))
                    tr_mel["notes"].append((cur_tick, max(PPQ // 8, int(dur_ticks * 0.88)), cur_pitch, vel))
                    cur_tick += dur_ticks

    # Kural kancalarını sırayla çağır (Faz 1+ kuralları kayıtlıysa doğrudan çalışır)
    for kspec in intent.get("kurallar", []):
        apply_rule(kspec["kural"], score, kspec)

    return score


def render_intent_to_midi(intent_path: Path, out_midi: Path, seed_override: int | None = None,
                          skip_validate: bool = False, allow_skeleton: bool = False) -> Score:
    if not skip_validate:
        rep = director.validate(intent_path, allow_skeleton=allow_skeleton)
        if rep.e:
            raise ValueError("director.validate başarısız:\n  " + "\n  ".join(rep.e))
    intent = json.loads(intent_path.read_text(encoding="utf-8"))
    score = compile_intent(intent, seed_override=seed_override)
    out_midi.parent.mkdir(parents=True, exist_ok=True)
    write_midi(
        out_midi,
        list(score.tracks.values()),
        ppq=score.ppq,
        tempo_bpm=score.tempo_bpm,
        time_sig=score.time_sig,
        tempo_changes=score.tempo_changes,
    )
    return score


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("intent", help="intents/*.json dosya yolu")
    ap.add_argument("--out", required=True, help="çıktı .mid dosya yolu")
    ap.add_argument("--seed", type=int, help="niyet dosyasındaki seed değerini geçersiz kıl")
    ap.add_argument("--skip-validate", action="store_true", help="director doğrulamasını atla (yalnızca test için)")
    ap.add_argument("--allow-skeleton", action="store_true", help="iskelet kural kartlarına izin ver (Faz 0-2 geçişi)")
    a = ap.parse_args()
    score = render_intent_to_midi(
        Path(a.intent),
        Path(a.out),
        seed_override=a.seed,
        skip_validate=a.skip_validate,
        allow_skeleton=a.allow_skeleton,
    )
    tot_notes = sum(len(tr["notes"]) for tr in score.tracks.values())
    print(f"MIDI yazıldı: {a.out} (seed={score.seed}, {len(score.tracks)} iz, {tot_notes} nota, "
          f"uygulanan={score.applied_rules}, kanca_bekleyen={score.unapplied_rules})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

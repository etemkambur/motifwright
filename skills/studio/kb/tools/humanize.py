#!/usr/bin/env python3
"""Deterministik insanlaştırma aracı (Faz 3 / Cilt 5 — Kural 30, 32 & CC1/CC11 nefes eğrisi).

Zorunlu sıra (RULES/CONFLICTS.md #1):
  1. ÖNCE örnek bankası atak telafisi (lab/velocity_table.json medyan onset_ms -> negatif kayma)
  2. SONRA stilistik mikro-zamanlama (laid-back + Gaussian motor gürültüsü + 1/f drift)
  3. Bas / kick kilitli (lock) izlerde laid-back = 0 ms (sadece çok dar ±2.5 ms motor titreşimi)
  4. Loop güvenli modda (--loop-safe) ilk ve son vuruş dikişinde kayma 0 ms
  5. Velocity şekillendirme: metrik aksan + cümle kemeri + lab monotonluk tavanı (vsco_violin_ens_pizz <= 110)
  6. Uzun yaylı/nefesli/koro izlerinde asimetrik CC1 (ve isteğe bağlı CC11) nefes eğrisi

Kullanım:
  python tools/humanize.py input.mid --out output.mid --seed 42 \\
      [--laid-back-ms 20] [--sigma-ms 6.5] [--no-attack-comp] [--loop-safe] [--cc-breath]
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from midiio import MidiFile, read_midi, write_midi  # noqa: E402

KB = Path(__file__).resolve().parents[1]
LAB_VEL_PATH = KB / "lab" / "velocity_table.json"
LAB_VEL_V4_PATH = KB / "lab" / "velocity_table_v4.json"
LAB_CC_PATH = KB / "lab" / "cc_response.json"
LAB_CC_V4_PATH = KB / "lab" / "cc_response_v4.json"

# İz adı -> (anahtar_kelimeler, lab_key, fallback_onset_ms, sustained_cc_breath, family) — spesifik eşleşmeler üstte!
TRACK_LAB_HINTS: list[tuple[tuple[str, ...], str | None, float, bool, str]] = [
    (("vsco_violin_ens_pizz",), "vsco_violin_ens_pizz", 2.0, False, "other"),
    (("vpo3_cello_sec_pizzicato", "cello pizz"), "vpo3_cello_sec_pizzicato", 15.0, False, "other"),
    (("vpo3_violin_sec_pizz", "violin pizz", "pizz"), "vpo3_violin_sec_pizz", 15.0, False, "other"),
    (("2nd violin", "2nd-violin", "vpo3_2nd_violin"), "vpo3_2nd_violin_sec_sustain", 210.0, True, "strings"),
    (("vpo3_violin_sec_sustain", "violin sec sustain", "1st violin", "strings sustain", "strings ensemble", "yaylı"), "vpo3_violin_sec_sustain", 125.0, True, "strings"),
    (("vsco_violin_ens_susvib", "vsco violin"), "vsco_violin_ens_susvib", 90.0, True, "strings"),
    (("violin", "keman"), "vpo3_violin_sec_sustain", 125.0, True, "strings"),
    (("viola", "viyola"), None, 100.0, True, "strings"),
    (("vsco_cello",), "vsco_cello_ens_susvib", 10.0, True, "strings"),
    (("cello", "çello"), "vpo3_cello_solo_sustain", 45.0, True, "strings"),
    (("bass clarinet", "bas klarnet", "bass-clarinet"), "vpo3_bass_clarinet_sustain", 90.0, True, "woodwind"),
    (("clarinet", "klarnet"), "vpo3_clarinet_solo_sustain", 90.0, True, "woodwind"),
    (("alto flute", "alto flüt", "alto-flute"), "vpo3_alto_flute_sustain", 80.0, True, "woodwind"),
    (("oboe", "obua"), "vpo3_oboe_solo_sustain", 70.0, True, "woodwind"),
    (("vsco_flute",), "vsco_flute_susvib", 45.0, True, "woodwind"),
    (("flute", "flüt"), "vpo3_flute_solo_sustain", 60.0, True, "woodwind"),
    (("ocarina", "okarina"), "ocarina_sfz", 15.0, True, "woodwind"),
    (("horn", "korno"), None, 80.0, True, "brass"),
    (("trumpet", "trompet"), None, 60.0, True, "brass"),
    (("trombone", "trombon"), None, 65.0, True, "brass"),
    (("choir female", "choir-female", "kadın koro"), "vpo3_choir_female_sustain", 75.0, True, "choir"),
    (("choir", "koro", "vox"), "vpo3_choir_mixed_sustain", 85.0, True, "choir"),
    (("ukulele", "uke"), "ukulele_sfz", 5.0, False, "plucked_guitar"),
    (("classical guitar", "nylon guitar", "klasik gitar", "spanish guitar"), "spanish_classical_guitar", 20.0, False, "plucked_guitar"),
    (("steel guitar", "steel string", "acoustic guitar", "akustik gitar", "ample guitar"), "fss_steel_string_guitar", 5.0, False, "plucked_guitar"),
    (("jazz guitar", "electric guitar", "elektro gitar", "caz gitar", "guitar", "gitar"), "electric_guitar_jazz_fsbs", 10.0, False, "plucked_guitar"),
    (("mikor", "felt piano", "keçe piyano", "kece piyano"), "mikor_piano_felt", 20.0, False, "keyboard"),
    (("osiris",), "osiris_piano_warm", 30.0, False, "keyboard"),
    (("upright kw", "upright_piano_kw"), "upright_piano_kw", 5.0, False, "keyboard"),
    (("upright",), "vsco_upright_piano", 5.0, False, "keyboard"),
    (("rhodes", "epiano", "electric piano"), "rhodes_jrhodes3d_st", 0.0, False, "keyboard"),
    (("celesta", "celeste"), "vpo3_celesta", 10.0, False, "keyboard"),
    (("harp", "arp"), "vpo3_harp_sustain", 5.0, False, "other"),
    (("marimba roll",), "sso_marimba_rolls", 55.0, False, "other"),
    (("marimba",), "sso_marimba_hits", 0.0, False, "other"),
    (("glass", "kristal"), "glass_sfz", 0.0, False, "other"),
    (("big little bass", "big_little_bass"), "big_little_bass_soft", 5.0, False, "bass"),
    (("finger bass", "parmak bas", "ample bass"), "finger_bass_yr", 10.0, False, "bass"),
    (("piano", "piyano"), "sso_grand_piano", 0.0, False, "keyboard"),
]

LOCKED_KEYWORDS = ("bass", "bas", "sub", "kick", "contrabass", "kontrbas", "tuba", "timpani")


def is_locked_track(name: str) -> bool:
    nl = name.lower()
    if "bass clarinet" in nl or "bas klarnet" in nl or "bass-clarinet" in nl:
        return False
    return any(k in nl for k in LOCKED_KEYWORDS)


def load_lab_profiles(lab_path: Path = LAB_VEL_PATH, v4_path: Path = LAB_VEL_V4_PATH) -> dict:
    """lab/velocity_table.json ve lab/velocity_table_v4.json dosyalarını birleştirerek okur."""
    merged: dict = {}
    for p in (lab_path, v4_path):
        if p and p.exists():
            try:
                merged.update(json.loads(p.read_text(encoding="utf-8")).get("enstrumanlar", {}))
            except Exception:
                pass
    return merged


def load_cc_profiles(cc_path: Path = LAB_CC_PATH, cc_v4_path: Path = LAB_CC_V4_PATH) -> dict:
    """lab/cc_response.json ve lab/cc_response_v4.json dosyalarını birleştirerek okur."""
    merged: dict = {}
    for p in (cc_path, cc_v4_path):
        if p and p.exists():
            try:
                merged.update(json.loads(p.read_text(encoding="utf-8")).get("enstrumanlar", {}))
            except Exception:
                pass
    return merged


def _resolve_preferred_cc(lab_key: str | None, family: str, cc_profiles: dict) -> int | None:
    """Part 1 CC ölçümüne göre enstrüman için doğru ifade CC kanalını seçer (1, 11 veya None)."""
    if lab_key == "mikor_piano_felt":
        return 11  # Mikor_Piano_Felt.sfz: CC11 +6.00 dB ölçüldü, CC1 0.00 dB
    if lab_key and lab_key in cc_profiles:
        oz = cc_profiles[lab_key].get("ozet", {})
        c1 = abs(float((oz.get("cc1") or {}).get("seviye_0_to_127_delta_db", 0.0)))
        c11 = abs(float((oz.get("cc11") or {}).get("seviye_0_to_127_delta_db", 0.0)))
        if c1 >= 6.0:
            return 1
        if c11 >= 4.0:
            return 11
    if family in ("strings", "woodwind", "brass", "choir"):
        return 1
    return None


def resolve_track_profile(
    track_name: str,
    lab_profiles: dict,
    explicit_lab_key: str | None = None,
    cc_profiles: dict | None = None,
) -> dict:
    """İz adından atak telafisi (ms), aile, monotonluk tavanı ve doğru CC1/CC11 yönlendirmesini çözer."""
    nl = track_name.lower()
    lab_key = explicit_lab_key
    fallback_ms = 0.0
    sustained = False
    family = "other"

    if lab_key is None:
        for kws, lk, fb, sus, fam in TRACK_LAB_HINTS:
            if any(w in nl for w in kws):
                lab_key = lk
                fallback_ms = fb
                sustained = sus
                family = fam
                break
    else:
        for kws, lk, fb, sus, fam in TRACK_LAB_HINTS:
            if lk == lab_key:
                fallback_ms = fb
                sustained = sus
                family = fam
                break

    onset_ms = fallback_ms
    vel_max_safe = 122
    monotone = True
    if lab_key and lab_key in lab_profiles:
        info = lab_profiles[lab_key]
        med = info.get("onset_ms_medyan")
        if isinstance(med, (int, float)):
            # < 3 ms anlık ataklarda 0 ms telafi; >= 3 ms'de en yakın 5 ms'ye yuvarla
            onset_ms = 0.0 if med < 3.0 else round(float(med) / 5.0) * 5.0
        monotone = bool(info.get("velocity_monoton_artiyor", True))
        if not monotone and "pizz" in lab_key:
            vel_max_safe = 110  # vsco_violin_ens_pizz v112->v127 -5.95 dB düşüş koruması (ölçüldü)

    # Pizzicato/staccato iz adında geçiyorsa yavaş sustain telafisi uygulama
    if any(w in nl for w in ("pizz", "stac", "spic", "perc", "drum")):
        sustained = False
        if explicit_lab_key is None and onset_ms > 20.0:
            onset_ms = 15.0 if "pizz" in nl else 0.0

    pref_cc = _resolve_preferred_cc(lab_key, family, cc_profiles or {})

    return {
        "lab_key": lab_key,
        "family": family,
        "preferred_cc": pref_cc,
        "onset_comp_ms": float(onset_ms),
        "sustained": sustained,
        "vel_max_safe": vel_max_safe,
        "monotone": monotone,
        "locked": is_locked_track(track_name),
    }


def ms_to_ticks(ms: float, ppq: int, usec_per_quarter: int) -> int:
    return int(round(ms * 1000.0 * ppq / float(usec_per_quarter)))


def apply_woodwind_breathing(
    notes: list[tuple[int, int, int, int]],
    ppq: int,
    bar_ticks: int,
    us_per_q: int,
    rng: random.Random,
) -> list[tuple[int, int, int, int]]:
    """Üflemeli (woodwind) fiziksel nefes kuralı: her 2-4 ölçüde zorunlu 250-450 ms nefes boşluğu açar."""
    if len(notes) < 2:
        return notes
    ordered = sorted(notes, key=lambda x: (x[0], x[2]))
    out = [list(x) for x in ordered]
    phrase_start = out[0][0]
    next_limit = phrase_start + int(round(bar_ticks * rng.uniform(2.0, 3.8)))
    for i in range(len(out) - 1):
        s, d, _p, _v = out[i]
        ns = out[i + 1][0]
        existing_gap_ms = (ns - (s + d)) * (us_per_q / 1000.0) / float(ppq)
        if existing_gap_ms >= 250.0:
            phrase_start = ns
            next_limit = phrase_start + int(round(bar_ticks * rng.uniform(2.0, 3.8)))
            continue
        if ns >= next_limit:
            breath_ms = rng.uniform(260.0, 420.0)
            breath_ticks = ms_to_ticks(breath_ms, ppq, us_per_q)
            target_end = ns - breath_ticks
            min_dur = max(ppq // 8, 60)
            if target_end - s >= min_dur:
                out[i][1] = target_end - s
            else:
                out[i][1] = max(min_dur, min(d, max(min_dur, ns - s - ms_to_ticks(250.0, ppq, us_per_q))))
            phrase_start = ns
            next_limit = phrase_start + int(round(bar_ticks * rng.uniform(2.0, 3.8)))
    return [(int(s), int(d), int(p), int(v)) for s, d, p, v in out]


def apply_plucked_guitar_physics(
    notes: list[tuple[int, int, int, int]],
    track_name: str,
    ppq: int,
    us_per_q: int,
    rng: random.Random,
) -> list[tuple[int, int, int, int]]:
    """Gitar/Ukulele (plucked_guitar) fiziksel çalım:
    1) Maks 6 ses (ukulele maks 4 ses) polifoni sınırı
    2) Eşzamanlı akorlarda 18-35 ms doğal parmak taraması (strum)
    3) Yumuşak let-ring uzatma (aynı perdeye veya sonraki akora çakışmadan).
    """
    if not notes:
        return notes
    max_voices = 4 if any(w in track_name.lower() for w in ("ukulele", "uke")) else 6
    ordered = sorted(notes, key=lambda x: (x[0], x[2]))
    win = max(1, ppq // 16)
    groups: list[list[tuple[int, int, int, int]]] = []
    for n in ordered:
        if not groups or (n[0] - groups[-1][0][0]) > win:
            groups.append([n])
        else:
            groups[-1].append(n)

    out: list[tuple[int, int, int, int]] = []
    for gi, grp in enumerate(groups):
        grp_sorted = sorted(grp, key=lambda x: x[2])  # pesten tize
        if len(grp_sorted) > max_voices:
            # Bas telini + üst melodik telleri koruyarak maks tel sayısına indirge
            grp_sorted = [grp_sorted[0]] + grp_sorted[-(max_voices - 1):]
        next_grp_start = groups[gi + 1][0][0] if gi + 1 < len(groups) else None
        if len(grp_sorted) >= 2:
            total_strum_ms = rng.uniform(18.0, 35.0)
            step_ms = total_strum_ms / float(len(grp_sorted) - 1)
        else:
            step_ms = 0.0
        for si, (s, d, p, v) in enumerate(grp_sorted):
            strum_ticks = ms_to_ticks(si * step_ms, ppq, us_per_q) if step_ms > 0 else 0
            ns = s + strum_ticks
            nd = d
            # Yumuşak let-ring: sonraki grup başlangıcına kadar (maks 1.5 vuruş ek) doğal tınlama
            if next_grp_start is not None and next_grp_start > ns + nd:
                ring_end = min(next_grp_start - 12, ns + nd + int(round(ppq * 1.5)))
                if ring_end > ns + nd:
                    nd = ring_end - ns
            out.append((int(ns), int(max(ppq // 16, nd)), int(p), int(v)))
    return sorted(out, key=lambda x: (x[0], x[2]))


def generate_string_bow_cc(
    notes: list[tuple[int, int, int, int]],
    ppq: int,
    cc_num: int = 1,
    cc_min: int = 44,
    cc_max: int = 108,
    rng: random.Random | None = None,
) -> list[tuple[int, int, int]]:
    """Yaylılar (strings) fiziksel yay hareketi: uzun notalarda düz org çizgisi yerine yumuşak CC1 dalgalanması."""
    if not notes:
        return []
    r = rng or random.Random(0)
    ordered = sorted(notes, key=lambda x: x[0])
    spans: list[tuple[int, int]] = []
    for s, d, _p, _v in ordered:
        if not spans or s > spans[-1][1] + ppq // 3:
            spans.append((s, s + d))
        else:
            spans[-1] = (spans[-1][0], max(spans[-1][1], s + d))
    events: list[tuple[int, int, int]] = []
    step = max(ppq // 4, 60)
    for t0, t1 in spans:
        dur = max(1, t1 - t0)
        n_steps = max(4, int(dur // step))
        peak_u = 0.56 + r.uniform(-0.06, 0.06)
        hi = min(122, cc_max + r.randint(-5, 5))
        lo = max(28, cc_min + r.randint(-4, 4))
        for si in range(n_steps + 1):
            u = si / n_steps
            t = int(round(t0 + u * dur))
            arch = math.sin((u / peak_u) * (math.pi / 2.0)) if u <= peak_u else math.cos(((u - peak_u) / max(1e-6, 1.0 - peak_u)) * (math.pi / 2.0))
            bow_wave = 0.08 * math.sin(2.0 * math.pi * u * 1.5)  # nazik yay ağırlık dalgalanması
            val = int(round(lo + (hi - lo) * max(0.0, min(1.0, 0.22 + 0.78 * max(0.0, arch) + bow_wave))))
            events.append((t, cc_num, max(24, min(124, val))))
    return sorted(events, key=lambda e: (e[0], e[1]))


def generate_breath_cc(
    notes: list[tuple[int, int, int, int]],
    ppq: int,
    cc_min: int = 38,
    cc_max: int = 112,
    write_cc11: bool = False,
    primary_cc: int = 1,
    rng: random.Random | None = None,
) -> list[tuple[int, int, int]]:
    """Uzun cümleler için asimetrik nefes eğrisi (zirve ~%60 konumda, cümle sonu geri çekilme)."""
    if not notes:
        return []
    r = rng or random.Random(0)
    ordered = sorted(notes, key=lambda x: x[0])
    # Eşzamanlı akor başlangıçlarını tek cümle olayında birleştir
    spans: list[tuple[int, int]] = []
    for s, d, _p, _v in ordered:
        if not spans or s > spans[-1][1] + ppq // 2:
            spans.append((s, s + d))
        else:
            spans[-1] = (spans[-1][0], max(spans[-1][1], s + d))

    events: list[tuple[int, int, int]] = []
    step = max(ppq // 4, 60)
    for idx, (t0, t1) in enumerate(spans):
        dur = max(1, t1 - t0)
        # Cümle zirvesi %58-%66 arası asimetrik
        peak_u = 0.62 + r.uniform(-0.04, 0.04)
        local_hi = min(124, max(cc_min + 12, cc_max + r.randint(-6, 4)))
        local_lo = max(24, cc_min + r.randint(-4, 4))
        n_steps = max(3, int(dur // step))
        for si in range(n_steps + 1):
            u = si / n_steps
            t = int(round(t0 + u * dur))
            if u <= peak_u:
                frac = math.sin((u / peak_u) * (math.pi / 2.0))
            else:
                frac = math.cos(((u - peak_u) / max(1e-6, 1.0 - peak_u)) * (math.pi / 2.0))
            val = int(round(local_lo + (local_hi - local_lo) * (0.25 + 0.75 * max(0.0, frac))))
            val = max(24, min(124, val))
            events.append((t, primary_cc, val))
            if write_cc11 and primary_cc != 11:
                v11 = max(48, min(124, int(round(78 + (val - 75) * 0.45))))
                events.append((t, 11, v11))
        # Cümleler arası nefes düşüşü
        if idx + 1 < len(spans):
            gap_t = min(t1, spans[idx + 1][0] - 10)
            if gap_t > t0:
                dip = max(24, int(round(local_lo * 0.85)))
                events.append((gap_t, primary_cc, dip))
    return sorted(events, key=lambda e: (e[0], e[1]))


def humanize_midi(
    mf: MidiFile,
    seed: int = 42,
    laid_back_ms: float = 20.0,
    sigma_ms: float = 6.5,
    drift_ms: float = 3.0,
    vel_sigma: float = 5.5,
    apply_attack_comp: bool = True,
    loop_safe: bool = False,
    cc_breath: bool = True,
    write_cc11: bool = False,
    track_overrides: dict[str, dict] | None = None,
    lab_path: Path = LAB_VEL_PATH,
) -> tuple[list[dict], dict]:
    """MidiFile nesnesini insanlaştırır; (tracks_for_write_midi, report_dict) döner."""
    rng = random.Random(int(seed))
    lab_profiles = load_lab_profiles(lab_path)
    cc_profiles = load_cc_profiles()
    overrides = track_overrides or {}

    max_end = max((n.end for n in mf.notes), default=0)
    ppq = mf.ppq
    num = mf.time_sigs[0][1] if mf.time_sigs else 4
    den = mf.time_sigs[0][2] if mf.time_sigs else 4
    bar_ticks = int(round(ppq * 4 * num / den))

    tracks_out: list[dict] = []
    report: dict = {"seed": int(seed), "tracks": {}, "loop_safe": loop_safe, "attack_comp": apply_attack_comp}

    for ti, name in enumerate(mf.track_names):
        tr_notes = [n for n in mf.notes if n.track == ti]
        tr_cc = [(t, cc, val) for (tti, t, _ch, cc, val) in mf.cc_events if tti == ti]
        if not tr_notes and not tr_cc:
            continue

        ov = overrides.get(name, {})
        prof = resolve_track_profile(name, lab_profiles, explicit_lab_key=ov.get("lab_key"), cc_profiles=cc_profiles)
        family = str(ov.get("family", prof["family"]))
        locked = bool(ov.get("locked", prof["locked"]))
        comp_ms = float(ov.get("attack_comp_ms", prof["onset_comp_ms"])) if apply_attack_comp else 0.0
        target_lb = 0.0 if locked else float(ov.get("laid_back_ms", laid_back_ms))
        local_sig = min(2.5, sigma_ms * 0.35) if locked else float(ov.get("sigma_ms", sigma_ms))
        local_drift = 0.8 if locked else float(ov.get("drift_ms", drift_ms))

        # 1/f benzeri yumuşatılmış uzun erimli sürüklenme (AR(1) rho=0.82)
        drift_state = 0.0
        out_notes: list[tuple[int, int, int, int]] = []
        applied_lb_ms: list[float] = []
        applied_total_ms: list[float] = []
        ch = tr_notes[0].channel if tr_notes else 0

        # Eşzamanlı akor notalarını aynı temel zamanlamaya yakın tut (el yayılımı <= ±3 ms)
        tr_notes_sorted = sorted(tr_notes, key=lambda n: (n.start, n.pitch))
        chord_shift_cache: dict[int, float] = {}

        for idx, n in enumerate(tr_notes_sorted):
            us_per_q = mf.tempo_at(n.start)
            is_seam = loop_safe and (n.start < ppq or (max_end - n.start) <= ppq)

            # 1) ÖNCE atak telafisi (negatif ms)
            step1_comp_ms = -comp_ms if not is_seam else 0.0

            # 2) SONRA laid-back + Gaussian + korelasyonlu drift
            if is_seam:
                step2_lb_ms = 0.0
            else:
                if n.start in chord_shift_cache:
                    # Akor içi mikro el yayılımı (±2.5 ms)
                    step2_lb_ms = chord_shift_cache[n.start] + max(-3.0, min(3.0, rng.gauss(0.0, 1.5)))
                else:
                    drift_state = 0.82 * drift_state + math.sqrt(1.0 - 0.82 ** 2) * rng.gauss(0.0, local_drift)
                    drift_state = max(-2.0 * local_drift, min(2.0 * local_drift, drift_state))
                    motor = max(-2.2 * local_sig, min(2.2 * local_sig, rng.gauss(0.0, local_sig)))
                    step2_lb_ms = target_lb + motor + drift_state
                    # Kural 30 güvenliği: laid-back izde aşırı erken (< -10 ms) veya aşırı geç (> 42 ms) kırp
                    if not locked:
                        step2_lb_ms = max(-6.0, min(42.0, step2_lb_ms))
                    else:
                        step2_lb_ms = max(-5.0, min(5.0, step2_lb_ms))
                    chord_shift_cache[n.start] = step2_lb_ms

            total_ms = step1_comp_ms + step2_lb_ms
            shift_ticks = ms_to_ticks(total_ms, ppq, us_per_q)
            new_start = max(0, n.start + shift_ticks)
            dur_ticks = max(ppq // 16, n.end - n.start)
            # Loop modunda son nota loop sınırını aşmasın
            if loop_safe and max_end > 0 and new_start + dur_ticks > max_end:
                dur_ticks = max(ppq // 16, max_end - new_start)

            # 3) Metrik aksan + cümle kemeri + seeded velocity şekillendirme
            pos_in_bar = (n.start % bar_ticks) / float(max(1, bar_ticks))
            if pos_in_bar < 0.05:
                metric_delta = 5.0
            elif abs(pos_in_bar - 0.5) < 0.05:
                metric_delta = 2.0
            elif abs(pos_in_bar - 0.25) < 0.05 or abs(pos_in_bar - 0.75) < 0.05:
                metric_delta = -2.0
            else:
                metric_delta = -4.0

            phrase_phase = ((n.start // bar_ticks) % 4) / 3.0
            phrase_delta = 4.0 * math.sin(phrase_phase * math.pi) - 1.5
            v_jit = rng.gauss(0.0, vel_sigma)
            new_vel = int(round(n.velocity + metric_delta + phrase_delta + v_jit))
            new_vel = max(20, min(prof["vel_max_safe"], new_vel))

            out_notes.append((new_start, dur_ticks, n.pitch, new_vel))
            applied_lb_ms.append(step2_lb_ms)
            applied_total_ms.append(total_ms)

        # 4) Aile bazlı fiziksel çalım kuralları (v4: woodwind nefes, plucked_guitar strum/let-ring/polifoni, strings yay hareketi)
        base_us_per_q = mf.tempo_at(out_notes[0][0]) if out_notes else 500_000
        if family == "woodwind" and not loop_safe:
            out_notes = apply_woodwind_breathing(out_notes, ppq, bar_ticks, base_us_per_q, rng)
        elif family == "plucked_guitar":
            out_notes = apply_plucked_guitar_physics(out_notes, name, ppq, base_us_per_q, rng)

        # 5) Uzun orkestral / ifade destekli izlerde doğru CC1 vs CC11 nefes/yay eğrisi (mevcut CC yoksa üret)
        pref_cc = prof.get("preferred_cc")
        has_cc1 = any(cc == 1 for _t, cc, _v in tr_cc)
        has_cc11 = any(cc == 11 for _t, cc, _v in tr_cc)
        if cc_breath:
            if prof["sustained"] and family == "strings" and not has_cc1:
                tr_cc = sorted(tr_cc + generate_string_bow_cc(out_notes, ppq, cc_num=1, rng=rng), key=lambda e: (e[0], e[1]))
            elif prof["sustained"] and pref_cc == 1 and not has_cc1:
                tr_cc = sorted(tr_cc + generate_breath_cc(out_notes, ppq, write_cc11=write_cc11, primary_cc=1, rng=rng), key=lambda e: (e[0], e[1]))
            elif pref_cc == 11 and not has_cc11:
                # Mikor_Piano_Felt.sfz (CC11 +6.0 dB ölçüldü): nazik cümle ifade eğrisi
                tr_cc = sorted(tr_cc + generate_breath_cc(out_notes, ppq, cc_min=72, cc_max=116, write_cc11=False, primary_cc=11, rng=rng), key=lambda e: (e[0], e[1]))

        tracks_out.append({"name": name, "channel": ch, "notes": out_notes, "cc": tr_cc, "program": mf.programs.get(ti)})
        vels_out = [v for _, _, _, v in out_notes]
        report["tracks"][name] = {
            "lab_key": prof["lab_key"],
            "family": family,
            "preferred_cc": pref_cc,
            "locked": locked,
            "attack_comp_ms": round(comp_ms, 2),
            "laid_back_mean_ms": round(statistics.mean(applied_lb_ms), 2) if applied_lb_ms else 0.0,
            "laid_back_sigma_ms": round(statistics.pstdev(applied_lb_ms), 2) if len(applied_lb_ms) > 1 else 0.0,
            "total_shift_mean_ms": round(statistics.mean(applied_total_ms), 2) if applied_total_ms else 0.0,
            "velocity_mean": round(statistics.mean(vels_out), 2) if vels_out else 0.0,
            "velocity_sigma": round(statistics.pstdev(vels_out), 2) if len(vels_out) > 1 else 0.0,
            "cc_count": len(tr_cc),
            "vel_max_safe": prof["vel_max_safe"],
            "reliability": "ölçüldü" if prof["lab_key"] else "sezgisel",
        }

    return tracks_out, report


def humanize_file(
    in_midi: Path,
    out_midi: Path,
    seed: int = 42,
    laid_back_ms: float = 20.0,
    sigma_ms: float = 6.5,
    drift_ms: float = 3.0,
    vel_sigma: float = 5.5,
    apply_attack_comp: bool = True,
    loop_safe: bool = False,
    cc_breath: bool = True,
    write_cc11: bool = False,
    track_overrides: dict[str, dict] | None = None,
) -> dict:
    mf = read_midi(in_midi)
    tracks_out, report = humanize_midi(
        mf,
        seed=seed,
        laid_back_ms=laid_back_ms,
        sigma_ms=sigma_ms,
        drift_ms=drift_ms,
        vel_sigma=vel_sigma,
        apply_attack_comp=apply_attack_comp,
        loop_safe=loop_safe,
        cc_breath=cc_breath,
        write_cc11=write_cc11,
        track_overrides=track_overrides,
    )
    tempo_changes = [(t, 60_000_000.0 / us) for t, us in sorted(mf.tempos)] if mf.tempos else [(0, 120.0)]
    ts_changes = sorted(mf.time_sigs) if mf.time_sigs else [(0, 4, 4)]
    out_midi.parent.mkdir(parents=True, exist_ok=True)
    write_midi(
        out_midi,
        tracks_out,
        ppq=mf.ppq,
        tempo_bpm=tempo_changes[0][1],
        time_sig=(ts_changes[0][1], ts_changes[0][2]),
        tempo_changes=tempo_changes,
        time_sig_changes=ts_changes,
    )
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input_midi", help="Girdi MIDI dosyası (.mid)")
    ap.add_argument("--out", required=True, help="Çıktı insanlaştırılmış MIDI dosyası")
    ap.add_argument("--seed", type=int, default=42, help="Deterministik rastgelelik tohumu")
    ap.add_argument("--laid-back-ms", type=float, default=20.0, help="Kilitli olmayan izler için ortalama laid-back kayma (ms)")
    ap.add_argument("--sigma-ms", type=float, default=6.5, help="Gaussian motor gürültüsü standart sapması (ms)")
    ap.add_argument("--drift-ms", type=float, default=3.0, help="Uzun erimli 1/f benzeri sürüklenme (ms)")
    ap.add_argument("--vel-sigma", type=float, default=5.5, help="Velocity mikro-sapması")
    ap.add_argument("--no-attack-comp", action="store_true", help="Örnek bankası atak telafisini devre dışı bırak")
    ap.add_argument("--loop-safe", action="store_true", help="Loop başı ve sonundaki dikiş vuruşlarını sıfır kaymada tut")
    ap.add_argument("--no-cc-breath", action="store_true", help="CC1 nefes eğrisi üretimini kapat")
    ap.add_argument("--cc11", action="store_true", help="CC1 ile birlikte CC11 nefes eğrisi de yaz")
    ap.add_argument("--report-json", help="İnsanlaştırma özet raporunu JSON olarak kaydet")
    a = ap.parse_args()

    rep = humanize_file(
        Path(a.input_midi),
        Path(a.out),
        seed=a.seed,
        laid_back_ms=a.laid_back_ms,
        sigma_ms=a.sigma_ms,
        drift_ms=a.drift_ms,
        vel_sigma=a.vel_sigma,
        apply_attack_comp=not a.no_attack_comp,
        loop_safe=a.loop_safe,
        cc_breath=not a.no_cc_breath,
        write_cc11=a.cc11,
    )
    if a.report_json:
        Path(a.report_json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.report_json).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    for tname, info in rep["tracks"].items():
        print(
            f"  [{tname:18}] comp={-info['attack_comp_ms']:+6.1f}ms  "
            f"lb={info['laid_back_mean_ms']:+5.1f}±{info['laid_back_sigma_ms']:.1f}ms  "
            f"vel={info['velocity_mean']:.1f}±{info['velocity_sigma']:.1f}  cc={info['cc_count']}"
        )
    print(f"İnsanlaştırılmış MIDI yazıldı: {a.out} (seed={a.seed})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

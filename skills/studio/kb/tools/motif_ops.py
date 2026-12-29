#!/usr/bin/env python3
"""Motif DNA dönüşüm operatörleri (Faz 1.2 / Cilt 1):
inversion, retrograde, augmentation, diminution, sequence, fragmentation + MIDI üretimi.
Bağımlılıksız (yalnızca standart kütüphane + tools/midiio.py + tools/lint_midi.py).

Motif DNA Şeması (motifs/*.json):
  {
    "id": "m01_ornek",
    "ritim_iskeleti": [1.0, 0.5, 0.5, 2.0],   # N nota süresi (vuruş)
    "aralik_profili": [2, 2, -4],             # N-1 ardışık yarım ses aralığı (veya N uzunlukta döngüsel)
    "kontur": "yükselen-düşen",
    "operatorler_uygulanmis": [],
    "guvenilirlik": "teorik"
  }

Kullanım:
  python tools/motif_ops.py motifs/m01_arch_minor.json --op inversion --start-pitch 60 --out out.mid
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint_midi import parse_key  # noqa: E402
from midiio import write_midi  # noqa: E402


REQUIRED_KEYS = ("id", "ritim_iskeleti", "aralik_profili", "kontur", "operatorler_uygulanmis", "guvenilirlik")


def validate_motif(motif: dict) -> list[str]:
    """Motif DNA sözlüğünü doğrular; hata listesi döner (boş = geçerli)."""
    errs: list[str] = []
    for k in REQUIRED_KEYS:
        if k not in motif:
            errs.append(f"Zorunlu alan eksik: {k}")
    if errs:
        return errs
    rh = motif["ritim_iskeleti"]
    iv = motif["aralik_profili"]
    if not isinstance(rh, list) or len(rh) < 2 or any(not isinstance(x, (int, float)) or x <= 0 for x in rh):
        errs.append("ritim_iskeleti en az 2 pozitif sayı içermelidir")
    if not isinstance(iv, list) or len(iv) < 1 or any(not isinstance(x, int) for x in iv):
        errs.append("aralik_profili en az 1 tamsayı içermelidir")
    if isinstance(rh, list) and isinstance(iv, list) and len(iv) not in (len(rh) - 1, len(rh)):
        errs.append(f"aralik_profili uzunluğu ({len(iv)}) ritim_iskeleti-1 ({len(rh) - 1}) veya ritim_iskeleti ({len(rh)}) olmalıdır")
    if motif["guvenilirlik"] not in ("teorik", "ölçüldü", "sezgisel"):
        errs.append(f"Geçersiz güvenilirlik etiketi: {motif['guvenilirlik']}")
    return errs


def _contour_label(intervals: list[int]) -> str:
    if not intervals:
        return "yatay"
    pos = any(x > 0 for x in intervals)
    neg = any(x < 0 for x in intervals)
    if pos and not neg:
        return "yükselen"
    if neg and not pos:
        return "düşen"
    if not pos and not neg:
        return "yatay"
    mid = max(1, len(intervals) // 2)
    first_sum = sum(intervals[:mid])
    second_sum = sum(intervals[mid:])
    if first_sum > 0 and second_sum < 0:
        return "yükselen-düşen"
    if first_sum < 0 and second_sum > 0:
        return "düşen-yükselen"
    return "dalgalı"


def _clone_with(motif: dict, rhythms: list[float], intervals: list[int], op_name: str) -> dict:
    out = copy.deepcopy(motif)
    out["ritim_iskeleti"] = [round(float(r), 4) for r in rhythms]
    out["aralik_profili"] = [int(x) for x in intervals]
    out["kontur"] = _contour_label(out["aralik_profili"])
    ops = list(out.get("operatorler_uygulanmis") or [])
    ops.append(op_name)
    out["operatorler_uygulanmis"] = ops
    return out


def _effective_intervals(motif: dict) -> list[int]:
    """N notalık ritim iskeleti için tam N-1 aralık listesi döndürür."""
    n_notes = len(motif["ritim_iskeleti"])
    iv = list(motif["aralik_profili"])
    return iv[: max(n_notes - 1, 0)]


def inversion(motif: dict) -> dict:
    """Melodik ters çevirme (ayna): tüm aralıkların işaretini tersler (+k -> -k)."""
    iv = [-int(x) for x in motif["aralik_profili"]]
    return _clone_with(motif, list(motif["ritim_iskeleti"]), iv, "inversion")


def retrograde(motif: dict) -> dict:
    """Geriden okuma (yengeç): nota sırasını ve ritmi ters çevirir.
    Pitches [p0, p1, ..., pk] ters çevrildiğinde [pk, ..., p1, p0] olur;
    ardışık aralıklar [-iv_{k-1}, ..., -iv_0] biçiminde terslenir ve işaret değiştirir."""
    rh = list(reversed(motif["ritim_iskeleti"]))
    eff_iv = _effective_intervals(motif)
    rev_iv = [-int(x) for x in reversed(eff_iv)]
    return _clone_with(motif, rh, rev_iv, "retrograde")


def retrograde_inversion(motif: dict) -> dict:
    """Önce ters çevirme, sonra geriden okuma (RI)."""
    return retrograde(inversion(motif))


def augmentation(motif: dict, factor: float = 2.0, max_beats: float = 8.0) -> dict:
    """Ritmik genişletme: tüm nota sürelerini factor (varsayılan 2.0) ile çarpar."""
    if factor <= 0:
        raise ValueError("factor > 0 olmalıdır")
    rh = [min(max_beats, float(r) * factor) for r in motif["ritim_iskeleti"]]
    return _clone_with(motif, rh, list(motif["aralik_profili"]), f"augmentation({factor:g}x)")


def diminution(motif: dict, factor: float = 0.5, min_beats: float = 0.125) -> dict:
    """Ritmik daraltma: tüm nota sürelerini factor (varsayılan 0.5) ile ölçekler."""
    if factor <= 0:
        raise ValueError("factor > 0 olmalıdır")
    rh = [max(min_beats, float(r) * factor) for r in motif["ritim_iskeleti"]]
    return _clone_with(motif, rh, list(motif["aralik_profili"]), f"diminution({factor:g}x)")


def fragmentation(motif: dict, start_idx: int = 0, length: int = 3, repeat: int = 1) -> dict:
    """Parçalama (fragmentation): motiftan çekirdek bir alt hücre (germ) kesip isteğe bağlı tekrarlar."""
    rh_src = list(motif["ritim_iskeleti"])
    eff_iv = _effective_intervals(motif)
    n = len(rh_src)
    length = max(2, min(length, n - start_idx))
    sub_rh = rh_src[start_idx : start_idx + length]
    sub_iv = eff_iv[start_idx : start_idx + length - 1]
    if repeat <= 1:
        return _clone_with(motif, sub_rh, sub_iv, f"fragmentation({start_idx}:{start_idx + length})")

    # Alt hücreyi tekrar ederken köprü aralığı: hücre toplam yer değiştirmesinin tersi (aynı başlangıç perdesi)
    span = sum(sub_iv)
    full_rh: list[float] = []
    full_iv: list[int] = []
    for ri in range(repeat):
        if ri > 0:
            full_iv.append(-span)
        full_rh.extend(sub_rh)
        full_iv.extend(sub_iv)
    return _clone_with(motif, full_rh, full_iv, f"fragmentation({start_idx}:{start_idx + length}x{repeat})")


def sequence(motif: dict, steps: int = 3, transpose_semitones: int = 2) -> dict:
    """Sekans: motifi ardışık olarak steps kez transpose_semitones kadar kaydırarak zincirler."""
    if steps < 1:
        raise ValueError("steps >= 1 olmalıdır")
    rh_src = list(motif["ritim_iskeleti"])
    eff_iv = _effective_intervals(motif)
    span = sum(eff_iv)
    full_rh: list[float] = []
    full_iv: list[int] = []
    for si in range(steps):
        if si > 0:
            # Bir önceki tekrarın son notasından yeni tekrarın başlangıç notasına köprü aralığı
            full_iv.append(transpose_semitones - span)
        full_rh.extend(rh_src)
        full_iv.extend(eff_iv)
    return _clone_with(motif, full_rh, full_iv, f"sequence({steps}x,{transpose_semitones:+d}st)")


def _snap_to_scale(pitch: int, scale_pcs: set[int]) -> int:
    if (pitch % 12) in scale_pcs:
        return pitch
    for d in (1, -1, 2, -2):
        if (pitch + d) % 12 in scale_pcs:
            return pitch + d
    return pitch


def realize_pitches(motif: dict, start_pitch: int = 60, key: str | None = None) -> list[int]:
    """Motifi belirli başlangıç perdesinden MIDI nota dizisine çevirir (isteğe bağlı tonalite kilidi)."""
    scale_pcs = parse_key(key) if key else None
    p = _snap_to_scale(start_pitch, scale_pcs) if scale_pcs else start_pitch
    pitches = [p]
    for iv in _effective_intervals(motif):
        p = p + iv
        if scale_pcs:
            p = _snap_to_scale(p, scale_pcs)
        pitches.append(max(21, min(108, p)))
    return pitches


def to_midi_notes(
    motif: dict,
    start_pitch: int = 60,
    start_tick: int = 0,
    ppq: int = 480,
    key: str | None = None,
    base_velocity: int = 82,
    gate: float = 0.88,
) -> list[tuple[int, int, int, int]]:
    """Motifi (start_tick, dur_tick, pitch, velocity) dörtlülerine dönüştürür."""
    pitches = realize_pitches(motif, start_pitch=start_pitch, key=key)
    rhythms = motif["ritim_iskeleti"]
    out: list[tuple[int, int, int, int]] = []
    tick = start_tick
    n = len(rhythms)
    for i, (p, beats) in enumerate(zip(pitches, rhythms)):
        dur_ticks = max(ppq // 8, int(round(beats * ppq)))
        # Doğal cümle vurgusu (düz dinamik önlemi)
        accent = 6 if i == 0 else (-5 if i == n - 1 else (3 if i % 2 == 0 else -2))
        vel = max(24, min(124, base_velocity + accent))
        out.append((tick, max(ppq // 16, int(round(dur_ticks * gate))), p, vel))
        tick += dur_ticks
    return out


def apply_operator(motif: dict, op: str, **kwargs) -> dict:
    ops = {
        "inversion": lambda m: inversion(m),
        "retrograde": lambda m: retrograde(m),
        "retrograde_inversion": lambda m: retrograde_inversion(m),
        "augmentation": lambda m: augmentation(m, factor=kwargs.get("factor", 2.0)),
        "diminution": lambda m: diminution(m, factor=kwargs.get("factor", 0.5)),
        "sequence": lambda m: sequence(
            m,
            steps=kwargs.get("steps", 3),
            transpose_semitones=kwargs.get("transpose", 2),
        ),
        "fragmentation": lambda m: fragmentation(
            m,
            start_idx=kwargs.get("start_idx", 0),
            length=kwargs.get("length", 3),
            repeat=kwargs.get("repeat", 2),
        ),
    }
    if op not in ops:
        raise ValueError(f"Bilinmeyen operatör: {op}. Seçenekler: {', '.join(ops)}")
    return ops[op](motif)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("motif_json", help="motifs/*.json dosya yolu")
    ap.add_argument(
        "--op",
        choices=["none", "inversion", "retrograde", "retrograde_inversion", "augmentation", "diminution", "sequence", "fragmentation"],
        default="none",
    )
    ap.add_argument("--start-pitch", type=int, default=60)
    ap.add_argument("--key", help='İsteğe bağlı tonalite kilidi, ör. "C minor"')
    ap.add_argument("--steps", type=int, default=3, help="sequence tekrar sayısı")
    ap.add_argument("--transpose", type=int, default=2, help="sequence kaydırma (yarım ses)")
    ap.add_argument("--length", type=int, default=3, help="fragmentation nota sayısı")
    ap.add_argument("--repeat", type=int, default=2, help="fragmentation tekrar sayısı")
    ap.add_argument("--out", help="İsteğe bağlı demo MIDI çıktısı (.mid)")
    a = ap.parse_args()

    motif = json.loads(Path(a.motif_json).read_text(encoding="utf-8"))
    errs = validate_motif(motif)
    if errs:
        print("HATA:", "; ".join(errs), file=sys.stderr)
        return 1

    res = motif if a.op == "none" else apply_operator(
        motif, a.op, steps=a.steps, transpose=a.transpose, length=a.length, repeat=a.repeat
    )
    pitches = realize_pitches(res, start_pitch=a.start_pitch, key=a.key)
    print(json.dumps({"motif": res, "pitches": pitches}, ensure_ascii=False, indent=2))

    if a.out:
        notes = to_midi_notes(res, start_pitch=a.start_pitch, key=a.key)
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        write_midi(a.out, [{"name": "Piano", "channel": 0, "notes": notes}], tempo_bpm=96.0)
        print(f"MIDI yazıldı: {a.out} ({len(notes)} nota)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

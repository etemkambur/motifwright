#!/usr/bin/env python3
"""SFZ tarayıcı (Faz 0 lab): klasördeki .sfz dosyalarını ayrıştırır; bölge sayısı, tuş aralığı,
velocity katman haritası, EKSİK örnek dosyaları ve ampeg_attack değerlerini JSON'a yazar.
  python lab_scan_sfz.py C:\\SoundBanks\\SSO --out lab/sfz_sso.json
Güvenilirlik: 'ölçüldü' (diskten okunan gerçek yapı). Gerçek gecikme/ses seviyesi için lab_analyze_notes.py."""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import re
from collections import Counter
from pathlib import Path

HEADERS = ("global", "master", "group", "region", "control", "curve", "effect", "midi")
OPCODE = re.compile(r"([A-Za-z_][\w$]*)\s*=")


def _preprocess_sfz(path: Path, seen: set[Path], defines: dict[str, str]) -> str:
    """SFZ v2 ön işleyici: // yorumlarını siler, #define makrolarını uygular ve #include'ları yerinde açar."""
    if path in seen or not path.exists():
        return ""
    seen = seen | {path}
    text = path.read_text(encoding="utf-8", errors="replace")
    out_lines: list[str] = []
    for raw_line in text.splitlines():
        line = re.sub(r"//.*", "", raw_line)
        dm = re.match(r"^\s*#define\s+(\$\w+)\s+(.+?)\s*$", line)
        if dm:
            defines[dm.group(1)] = dm.group(2).strip()
            continue
        if defines:
            for k in sorted(defines, key=len, reverse=True):
                if k in line:
                    line = line.replace(k, defines[k])
        im = re.match(r'^\s*#include\s+"([^"]+)"+\s*$', line)
        if im:
            inc = (path.parent / im.group(1).replace("\\", "/")).resolve()
            out_lines.append(_preprocess_sfz(inc, seen, defines))
            continue
        out_lines.append(line)
    return "\n".join(out_lines)


def parse_sfz(path: Path, seen=None):
    seen = seen or set()
    if path in seen or not path.exists():
        return []
    text = _preprocess_sfz(path.resolve(), seen, {})
    out_regions, ctx = [], {h: {} for h in HEADERS}
    tokens = re.split(r"(<\w+>)", text)
    cur = None
    for t in tokens:
        m = re.fullmatch(r"<(\w+)>", t.strip())
        if m:
            cur = m.group(1)
            if cur == "region":
                ctx["region"] = {}
            elif cur == "group":
                ctx["group"] = {}
            elif cur == "master":
                ctx["master"] = {}
                ctx["group"] = {}
            elif cur == "global":
                ctrl = ctx["control"]
                ctx = {h: {} for h in HEADERS}
                ctx["control"] = ctrl
            continue
        if cur is None:
            continue
        # opcode=değer çiftleri (değerlerde boşluk olabilir: sample=)
        idx = [(x.start(), x.end(), x.group(1)) for x in OPCODE.finditer(t)]
        for n, (s, e, name) in enumerate(idx):
            val = t[e:(idx[n + 1][0] if n + 1 < len(idx) else len(t))].strip()
            if cur in ctx:
                ctx[cur][name] = val
        if cur == "region":
            merged = {}
            for h in ("global", "master", "group", "region"):
                merged.update(ctx[h])
            if "sample" in merged:
                merged["_default_path"] = ctx["control"].get("default_path", "")
                out_regions.append(merged)
                ctx["region"] = {}
                cur = "region_done"
    return out_regions


def note_num(v):
    if v is None:
        return None
    try:
        return int(v)
    except ValueError:
        names = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
        m = re.fullmatch(r"([a-gA-G])([#b]?)(-?\d+)", v)
        if not m:
            return None
        n = names[m.group(1).lower()] + (1 if m.group(2) == "#" else -1 if m.group(2) == "b" else 0)
        return (int(m.group(3)) + 1) * 12 + n


def scan(folder: Path):
    result = {"klasor": str(folder), "guvenilirlik": "ölçüldü", "dosyalar": []}
    for f in sorted(folder.rglob("*.sfz")):
        regs = parse_sfz(f.resolve())
        missing, layers, keys, attacks = [], Counter(), [], []
        for r in regs:
            sample_val = r["sample"].strip()
            if not sample_val.startswith("*"):
                samp = (f.parent / (r["_default_path"] + sample_val).replace("\\", "/"))
                if not samp.exists():
                    missing.append(str(samp.name))
            lo = note_num(r.get("lokey", r.get("key")))
            hi = note_num(r.get("hikey", r.get("key")))
            if lo is not None and hi is not None:
                keys.append((lo, hi))
            try:
                lo_v = int(str(r.get("lovel", 0)).split()[0])
            except ValueError:
                lo_v = 0
            try:
                hi_v = int(str(r.get("hivel", 127)).split()[0])
            except ValueError:
                hi_v = 127
            layers[(lo_v, hi_v)] += 1
            if "ampeg_attack" in r:
                try:
                    attacks.append(float(str(r["ampeg_attack"]).split()[0]))
                except ValueError:
                    pass
        result["dosyalar"].append({
            "sfz": str(f.relative_to(folder)),
            "bolge_sayisi": len(regs),
            "tus_araligi": [min(k[0] for k in keys), max(k[1] for k in keys)] if keys else None,
            "velocity_katmanlari": sorted(f"{a}-{b}" for a, b in layers),
            "velocity_katman_sayisi": len(layers),
            "ampeg_attack_sn_min_max": [min(attacks), max(attacks)] if attacks else None,
            "eksik_ornek_sayisi": len(missing),
            "eksik_ornek_ilk5": missing[:5],
        })
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = scan(Path(a.folder))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    for d in res["dosyalar"]:
        print(f"{d['sfz']:50} bölge={d['bolge_sayisi']:5} katman={d['velocity_katman_sayisi']:2} eksik={d['eksik_ornek_sayisi']}")

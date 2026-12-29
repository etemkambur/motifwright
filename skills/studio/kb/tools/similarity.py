#!/usr/bin/env python3
"""Özellik kartları arası benzerlik denetimi (11 parçanın birbirine benzemesini yakalar).
Kartlar analyze_reference.py --own ile üretilir.   Kullanım:
  python similarity.py renders/*_card.json
Çıkış kodu 1: en az bir çift 'çok benzer' bulundu.
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np


def _cos(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))


def _instrument_set(doc: dict) -> set[str]:
    if "aktif_enstrumanlar" in doc and isinstance(doc["aktif_enstrumanlar"], list):
        return {str(x).strip().lower() for x in doc["aktif_enstrumanlar"] if str(x).strip()}
    if "kadro" in doc and isinstance(doc["kadro"], list):
        out = set()
        for item in doc["kadro"]:
            if isinstance(item, dict) and item.get("enstruman"):
                out.add(str(item["enstruman"]).strip().lower())
            elif isinstance(item, str) and item.strip():
                out.add(item.strip().lower())
        return out
    return set()


def compare(a: dict, b: dict) -> dict:
    tempo_close = min(abs(a["tempo_bpm"] - b["tempo_bpm"]),
                      abs(a["tempo_bpm"] * 2 - b["tempo_bpm"]), abs(a["tempo_bpm"] - b["tempo_bpm"] * 2)) <= 3
    same_key = (a["tonalite"]["tonic"], a["tonalite"]["mode"]) == (b["tonalite"]["tonic"], b["tonalite"]["mode"])
    chroma = _cos(a["ortalama_chroma"], b["ortalama_chroma"])
    ba, bb = a["bant_yuzde"], b["bant_yuzde"]
    band_l1 = sum(abs(ba[k] - bb[k]) for k in ba)
    ca, cb = set(a.get("akor_dongusu_ilk16", [])), set(b.get("akor_dongusu_ilk16", []))
    chord_j = len(ca & cb) / max(len(ca | cb), 1)
    hits = [tempo_close, same_key, chroma > 0.92, band_l1 < 8, chord_j > 0.7]
    res = {"tempo_yakin": tempo_close, "ayni_tonalite": same_key, "chroma_cos": round(chroma, 3),
           "bant_l1": round(band_l1, 1), "akor_jaccard": round(chord_j, 2), "skor": sum(hits)}
    # v4 ek algısal ayrım raporlaması (geriye uyumlu)
    ia, ib = _instrument_set(a), _instrument_set(b)
    if ia and ib:
        pj = len(ia & ib) / max(len(ia | ib), 1)
        res["palet_jaccard"] = round(pj, 3)
        res["palet_yuksek_ortusme"] = pj > 0.50
    oa, ob = a.get("olcu"), b.get("olcu")
    if oa and ob:
        res["tempo_olcu_yakin"] = (abs(a["tempo_bpm"] - b["tempo_bpm"]) <= 6) and (str(oa).strip() == str(ob).strip())
    return res


def main(paths):
    cards = [(Path(p).name, json.loads(Path(p).read_text(encoding="utf-8"))) for p in paths]
    bad = 0
    for (na, a), (nb, b) in combinations(cards, 2):
        c = compare(a, b)
        if c["skor"] >= 3:
            bad += 1
            print(f"ÇOK BENZER ({c['skor']}/5)  {na} ↔ {nb}  {c}")
    print(f"\n{len(cards)} kart, {bad} benzer çift (eşik: 5 ölçütten ≥ 3)")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1:]))

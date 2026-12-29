#!/usr/bin/env python3
"""Director: kural seçici + niyet (intent) doğrulayıcı + portföy/çeşitlilik denetçisi + kural istatistiği.
Yalnızca standart kütüphane.

  python director.py validate intents/t01.json     # tek niyet dosyasını denetle
  python director.py portfolio                      # tüm intents/ klasörü: çeşitlilik ve kota denetimi
  python director.py usage                          # hangi kural kaç parçada kullanılmış

Çıkış kodu 1 = HATA var. Ajan, niyet dosyası bu denetimden hatasız geçmeden MIDI/RPP üretmez.
"""
from __future__ import annotations

import sys as _s
for _c in (_s.stdout, _s.stderr):
    if hasattr(_c, 'reconfigure'): _c.reconfigure(encoding='utf-8', errors='replace')
import argparse
import json
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

KB = Path(__file__).resolve().parents[1]
RULES_DIR = KB / "RULES"
INTENTS_DIR = KB / "intents"

LOOP_UNSAFE = {22, 31, 40}          # loop gövdesinde kullanılamaz: kapsam 'lineer' olmalı
MAX_USES = {2: 2, 7: 2}             # parça başına üst sınır
BUDGET = {(14, 15): 2}              # ortak bütçe
NEEDS_LAB = {30, 32}                # SFZ ölçüm tablosu gerektirir
NEEDS_MOTIF = {40}


def load_conflicts():
    return json.loads((RULES_DIR / "conflicts.json").read_text(encoding="utf-8"))


def card_status(rid: int) -> str:
    f = RULES_DIR / f"rule_{rid:02d}.yaml"
    if not f.exists():
        return "yok"
    m = re.search(r"^durum:\s*([a-z_]+)", f.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "yok"


class R:
    def __init__(self):
        self.e, self.w = [], []

    def err(self, m): self.e.append(m)
    def warn(self, m): self.w.append(m)


def sections_overlap(a, b):
    sa, sb = set(a.get("bolumler", [])), set(b.get("bolumler", []))
    if not sa or not sb:        # bölüm belirtilmemişse tüm parça kabul edilir
        return True
    return bool(sa & sb)


def validate(path: Path, allow_skeleton=False) -> R:
    r = R()
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except Exception as ex:
        r.err(f"JSON okunamadı: {ex}")
        return r

    for k in ("parca_id", "mod", "seed", "global", "gerilim_egrisi", "kadro", "kurallar"):
        if k not in d:
            r.err(f"Zorunlu alan yok: {k}")
    if r.e:
        return r
    g = d["global"]
    for k in ("tempo_bpm", "olcu", "tonalite"):
        if k not in g:
            r.err(f"global.{k} yok")
    if not isinstance(d["seed"], int):
        r.err("seed tamsayı olmalı (tekrarlanabilirlik)")
    if d["mod"] not in ("oyun", "album", "genel"):
        r.err("mod: oyun | album | genel")

    # gerilim eğrisi
    ge = sorted(d["gerilim_egrisi"], key=lambda s: s.get("olcu_baslangic", 0))
    prev_end = 0
    for s in ge:
        if not 0 <= s.get("gerilim", -1) <= 10:
            r.err(f"Bölüm {s.get('bolum')}: gerilim 0-10 arası olmalı")
        if s.get("olcu_baslangic", 0) != prev_end + 1 and prev_end:
            r.warn(f"Bölüm {s.get('bolum')} önceki bölümle bitişik değil (boşluk/örtüşme)")
        prev_end = s.get("olcu_bitis", prev_end)
    gs = [s.get("gerilim", 0) for s in ge]
    if gs and max(gs) - min(gs) < 5:
        r.warn("Gerilim eğrisi düz: max-min < 5 (FAILURE_MODES: sabit yoğunluk)")

    # Ölçü desteği (4/4, 3/4, 6/8 ve serbest varyantlar)
    valid_meters = {"4/4", "3/4", "6/8", "2/4", "5/4", "7/8", "serbest/4/4", "serbest->4/4"}
    olcu_str = str(g.get("olcu", "4/4")).strip()
    if olcu_str not in valid_meters:
        r.warn(f"Olağandışı ölçü: '{olcu_str}' (desteklenen: 4/4, 3/4, 6/8, 2/4, 5/4, 7/8)")

    # v4 niyet şeması doğrulaması (stil cozy_organic_v4* veya v4 şema sürümü aktifse)
    is_v4 = str(d.get("stil", "")).startswith("cozy_organic_v4") or d.get("schema_version") == 4
    if is_v4:
        if not d.get("golden_moment"):
            r.err("v4 zorunlu alan eksik: 'golden_moment' (parçada tekil altın an)")
        sm = d.get("scene_map")
        if not isinstance(sm, list) or len(sm) == 0:
            r.err("v4 zorunlu alan eksik: 'scene_map' (bölüm <-> hikâye sahnesi eşleşmesi)")
        scc = d.get("soru_cevap_cifti")
        if not isinstance(scc, list) or len(scc) < 2 or str(scc[0]).strip().lower() == str(scc[1]).strip().lower():
            r.err("v4 zorunlu alan eksik/hatalı: 'soru_cevap_cifti' en az 2 farklı tını içermeli")
        # Süre >= 180 sn ise breakdown zorunlu
        sure_sn = g.get("sure_sn")
        if sure_sn is None and ge and g.get("tempo_bpm"):
            total_bars = sum(max(1, int(s.get("olcu_bitis", 0)) - int(s.get("olcu_baslangic", 0)) + 1) for s in ge)
            bpb = 3.0 if olcu_str in ("3/4", "6/8") else 4.0
            sure_sn = total_bars * bpb * 60.0 / max(1.0, float(g["tempo_bpm"]))
        if sure_sn is not None and float(sure_sn) >= 180.0 and not d.get("breakdown"):
            r.err(f"v4 zorunlu alan eksik: süre {sure_sn:.0f} sn >= 180 sn olduğundan 'breakdown' bölümü zorunludur")

    # kurallar
    ks = d["kurallar"]
    def _parse_rule(entry):
        raw = entry["kural"]
        var = str(entry.get("varyant", "")).lower()
        if isinstance(raw, str):
            rl = raw.lower()
            if rl in ("40-v2", "k40-v2"):
                return 40, "v2"
            if rl in ("40-v3", "k40-v3"):
                return 40, "v3"
        return int(raw), var

    ids = [_parse_rule(k)[0] for k in ks]
    prim = [k for k in ks if k.get("rol") == "birincil"]
    if not 4 <= len(prim) <= 6:
        r.err(f"Birincil kural sayısı 4-6 olmalı (şu an {len(prim)})")
    if not any(k.get("parca_ozel") for k in ks):
        r.err("En az bir kural 'parca_ozel: true' işaretli olmalı (sadece bu parçada kullanılan imza kural)")
    for k in ks:
        rid, var = _parse_rule(k)
        if not 1 <= rid <= 40:
            r.err(f"Geçersiz kural no: {rid}")
            continue
        if not k.get("gerekce"):
            r.err(f"Kural {rid}: gerekçe boş (neden bu parçada?)")
        st = card_status(rid)
        if st in ("iskelet", "yok") and not allow_skeleton:
            r.err(f"Kural {rid}: kart '{st}' durumunda; önce ilgili Faz'da doldurulup 'taslak' olmalı")
        if rid in LOOP_UNSAFE and d["mod"] in ("oyun",) and k.get("kapsam", "ikisi") != "lineer":
            r.err(f"Kural {rid} loop gövdesinde kullanılamaz: kapsam 'lineer' olmalı")
        if rid in NEEDS_LAB and not g.get("lab_tablosu_hazir"):
            r.err(f"Kural {rid} Cilt 6 lab ölçüm tablosu ister: global.lab_tablosu_hazir=true değil")
        if rid in NEEDS_MOTIF and not (rid == 40 and var in ("v2", "k40-v2")) and not d.get("motifler"):
            r.err(f"Kural {rid} motif DNA kaydı ister: 'motifler' boş (K40-v3 için 'core_lydian' ekle veya v2 için varyant: 'v2' kullan)")
    cnt = Counter(ids)
    for rid, mx in MAX_USES.items():
        if cnt[rid] > mx:
            r.err(f"Kural {rid} parça başına en fazla {mx} kez")
    for pair, mx in BUDGET.items():
        if sum(cnt[x] for x in pair) > mx:
            r.err(f"Kural {pair} ortak bütçesi aşıldı (toplam ≤ {mx})")

    # çakışmalar
    conf = load_conflicts()
    byid = {}
    for k in ks:
        byid.setdefault(k["kural"], []).append(k)
    for c in conf:
        a, b = c["a"], c["b"]
        if a in byid and b in byid:
            for ka in byid[a]:
                for kb in byid[b]:
                    if not sections_overlap(ka, kb):
                        continue
                    if c["tip"] == "hard":
                        r.err(f"HARD çakışma: {a}↔{b} aynı bölümde ({c['not']})")
                    elif c["tip"] == "soft":
                        if not (ka.get("gerekce") and kb.get("gerekce")):
                            r.warn(f"Soft çakışma {a}↔{b}: iki kuralın da gerekçesi olmalı ({c['not']})")
                    elif c["tip"] == "scope":
                        r.warn(f"Kapsam notu {a}↔{b}: {c['not']}")
    # loop gereksinimi
    if g.get("loop", {}).get("gerekli") and not g["loop"].get("dikis_plani"):
        r.err("loop gerekli ama global.loop.dikis_plani yok (kuyruk sarma, başlangıç/bitiş akoru)")
    return r


def load_all():
    out = []
    for p in sorted(INTENTS_DIR.glob("*.json")):
        if p.name.startswith("_"):
            continue
        try:
            out.append((p.name, json.loads(p.read_text(encoding="utf-8"))))
        except Exception:
            pass
    return out


def _extract_palette(doc: dict) -> set[str]:
    if isinstance(doc.get("aktif_enstrumanlar"), list):
        return {str(x).strip().lower() for x in doc["aktif_enstrumanlar"] if str(x).strip()}
    if isinstance(doc.get("imza"), dict) and isinstance(doc["imza"].get("aktif_enstrumanlar"), list):
        return {str(x).strip().lower() for x in doc["imza"]["aktif_enstrumanlar"] if str(x).strip()}
    out = set()
    for item in doc.get("kadro", []) or []:
        if isinstance(item, dict) and item.get("enstruman"):
            out.add(str(item["enstruman"]).strip().lower())
        elif isinstance(item, str) and item.strip():
            out.add(item.strip().lower())
    return out


def _extract_opener(doc: dict) -> str | None:
    if doc.get("acilis_enstrumani"):
        return str(doc["acilis_enstrumani"]).strip().lower()
    if isinstance(doc.get("imza"), dict) and doc["imza"].get("acilis_enstrumani"):
        return str(doc["imza"]["acilis_enstrumani"]).strip().lower()
    kadro = doc.get("kadro") or []
    if kadro and isinstance(kadro[0], dict) and kadro[0].get("enstruman"):
        return str(kadro[0]["enstruman"]).strip().lower()
    return None


def _check_adjacent_v4_locks(items: list[tuple[str, dict]], r: R, strict_adjacent: bool = True) -> None:
    """FM#16 & FM#18: Ardışık tN <-> tN+1 algısal ayrım kilitleri."""
    for (na, a), (nb, b) in zip(items, items[1:]):
        # 1) Ardışık aynı açılış enstrümanı -> ERROR
        oa, ob = _extract_opener(a), _extract_opener(b)
        if oa and ob and oa == ob:
            r.err(f"FM#16 Ardışık aynı açılış enstrümanı: {na} ↔ {nb} ('{oa}')")
        # 2) Ardışık aktif enstrüman kümesi Jaccard > 0.50 -> ERROR/WARN
        pa, pb = _extract_palette(a), _extract_palette(b)
        if pa and pb:
            pj = len(pa & pb) / max(len(pa | pb), 1)
            if pj > 0.50:
                msg = f"FM#16 Ardışık kadro örtüşmesi yüksek: {na} ↔ {nb} (Jaccard={pj:.2f} > 0.50)"
                (r.err if strict_adjacent else r.warn)(msg)
        # 3) Ardışık |ΔBPM| <= 6 VE aynı ölçü -> ERROR/WARN
        ga = a.get("imza") or a.get("global") or {}
        gb = b.get("imza") or b.get("global") or {}
        ta, tb = ga.get("tempo_bpm"), gb.get("tempo_bpm")
        ma, mb = str(ga.get("olcu", "")).strip(), str(gb.get("olcu", "")).strip()
        if ta is not None and tb is not None and ma and mb:
            if abs(float(ta) - float(tb)) <= 6.0 and ma == mb:
                msg = f"FM#18 Ardışık tempo/ölçü kümelenmesi: {na} ({ta} BPM, {ma}) ↔ {nb} ({tb} BPM, {mb})"
                (r.err if strict_adjacent else r.warn)(msg)


def portfolio(strict_adjacent: bool = False):
    items = load_all()
    r = R()
    if len(items) < 2:
        print("Portföy denetimi için en az 2 niyet dosyası gerekli.")
        return r
    keys = Counter(d["global"].get("tonalite") for _, d in items)
    for k, n in keys.items():
        if n > 3:
            r.err(f"Tonalite kotası aşıldı: '{k}' {n} parçada (≤ 3)")
    for (na, a), (nb, b) in combinations(items, 2):
        ta, tb = a["global"].get("tempo_bpm", 0), b["global"].get("tempo_bpm", 0)
        if abs(ta - tb) <= 3 and a["global"].get("tonalite") == b["global"].get("tonalite"):
            r.warn(f"{na} ↔ {nb}: aynı tonalite ve tempo ±3 BPM")
        sa, sb = {k["kural"] for k in a["kurallar"]}, {k["kural"] for k in b["kurallar"]}
        j = len(sa & sb) / max(len(sa | sb), 1)
        if j > 0.6:
            r.warn(f"{na} ↔ {nb}: kural kümeleri %{100 * j:.0f} aynı (homojenlik riski)")
        # FM#11: benzer form oranları kontrolü
        def _form_ratios(doc):
            ge = sorted(doc.get("gerilim_egrisi", []), key=lambda s: s.get("olcu_baslangic", 0))
            lens = [max(1, int(s.get("olcu_bitis", 0)) - int(s.get("olcu_baslangic", 0)) + 1) for s in ge]
            tot = sum(lens)
            return [x / tot for x in lens] if tot and len(lens) >= 3 else []
        fa, fb = _form_ratios(a), _form_ratios(b)
        if fa and fb and len(fa) == len(fb) and max(abs(x - y) for x, y in zip(fa, fb)) <= 0.05:
            r.warn(f"{na} ↔ {nb}: benzer form oranları (FM#11 sahte çeşitlilik riski)")
    # FM#8 / CONSTRAINTS #7: 8'in katı bölüm uzunluğu kontrolü
    for name, doc in items:
        ge = doc.get("gerilim_egrisi", [])
        lens = [max(1, int(s.get("olcu_bitis", 0)) - int(s.get("olcu_baslangic", 0)) + 1) for s in ge]
        if len(lens) >= 4:
            mult8 = sum(1 for x in lens if x % 8 == 0)
            if mult8 / len(lens) >= 0.75:
                r.warn(f"{name}: bölümlerin %{100 * mult8 / len(lens):.0f}'i 8'in katı (FM#8 / CONSTRAINTS #7)")
    # v4 ardışık algısal ayrım kilitleri (FM#16, FM#18)
    _check_adjacent_v4_locks(items, r, strict_adjacent=strict_adjacent)
    openers = Counter(_extract_opener(d) for _, d in items)
    for k, n in openers.items():
        if k and n > 0.4 * len(items) and len(items) >= 4:
            r.warn(f"Açılış enstrümanı '{k}' parçaların %{100 * n / len(items):.0f}'inde (yapay zeka kalıbı)")
    return r


def portfolio_briefs(briefs_dir: Path) -> R:
    """TRACK_BRIEFS/t01..t12.yaml dosyaları üzerinde v4 portföy doğrulaması yürütür."""
    import yaml

    r = R()
    files = sorted(p for p in briefs_dir.glob("t*.yaml") if not p.name.startswith("_"))
    if len(files) < 2:
        r.err(f"Brif portföyü için en az 2 dosya gerekli: {briefs_dir}")
        return r
    items = [(p.name, yaml.safe_load(p.read_text(encoding="utf-8")) or {}) for p in files]

    # Tekil v4 zorunlu alanlar + 8'in katı yasağı + 3 dk+ breakdown
    for name, doc in items:
        imza = doc.get("imza") or {}
        if not doc.get("golden_moment"):
            r.err(f"{name}: 'golden_moment' eksik")
        if not isinstance(doc.get("scene_map"), list) or not doc["scene_map"]:
            r.err(f"{name}: 'scene_map' eksik")
        scc = imza.get("soru_cevap_cifti")
        if not isinstance(scc, list) or len(scc) < 2:
            r.err(f"{name}: 'soru_cevap_cifti' eksik")
        sure = imza.get("sure_sn", 0)
        if sure and float(sure) >= 180.0 and not doc.get("breakdown"):
            r.err(f"{name}: süre {sure} sn >= 180 sn ama 'breakdown' eksik")
        bolumler = imza.get("bolum_olculeri") or []
        bad8 = [x for x in bolumler if int(x) % 8 == 0]
        if bad8:
            r.err(f"{name}: 8'in katı bölüm uzunluğu yasak: {bad8}")

    # Ardışık algısal ayrım kilitleri (strict ERROR)
    _check_adjacent_v4_locks(items, r, strict_adjacent=True)

    # Tonalite kotası (<= 3) ve açılış enstrümanı oranı (< %40)
    keys = Counter((d.get("imza") or {}).get("tonik") for _, d in items)
    for k, n in keys.items():
        if k and n > 3:
            r.err(f"Tonalite kotası aşıldı: '{k}' {n} parçada (<= 3)")
    openers = Counter(_extract_opener(d) for _, d in items)
    for k, n in openers.items():
        if k and n >= 0.4 * len(items) and len(items) >= 4:
            r.err(f"Açılış enstrümanı '{k}' parçaların %{100 * n / len(items):.0f}'inde (>= %40)")
    return r


def usage():
    items = load_all()
    c = Counter()
    for _, d in items:
        for rid in {k["kural"] for k in d["kurallar"]}:
            c[rid] += 1
    n = max(len(items), 1)
    print(f"{len(items)} parça tarandı.")
    for rid in range(1, 41):
        pct = 100 * c[rid] / n
        flag = "  ← hiç kullanılmadı" if c[rid] == 0 else "  ← her yerde (≥ %60)" if pct >= 60 and n >= 4 else ""
        print(f"  Kural {rid:2}: {c[rid]:2} parça (%{pct:3.0f}){flag}")


def report(r: R) -> int:
    for m in r.e:
        print("HATA ", m)
    for m in r.w:
        print("UYARI", m)
    print(f"\nÖZET: {len(r.e)} hata, {len(r.w)} uyarı")
    return 1 if r.e else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate"); v.add_argument("intent"); v.add_argument("--allow-skeleton", action="store_true")
    pf = sub.add_parser("portfolio"); pf.add_argument("--briefs", help="TRACK_BRIEFS klasörünü doğrudan denetle"); pf.add_argument("--strict-adjacent", action="store_true")
    sub.add_parser("usage")
    a = ap.parse_args()
    if a.cmd == "validate":
        sys.exit(report(validate(Path(a.intent), a.allow_skeleton)))
    if a.cmd == "portfolio":
        if a.briefs:
            sys.exit(report(portfolio_briefs(Path(a.briefs))))
        sys.exit(report(portfolio(strict_adjacent=a.strict_adjacent)))
    usage()


if __name__ == "__main__":
    main()

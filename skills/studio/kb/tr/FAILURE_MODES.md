# Yapay zeka besteci hata kataloğu (kaçınılacaklar + ölçülecekler)

Her madde: belirti → neden → ölçüm/dedektör. `director.py portfolio`, `lint_midi.py`, `measure.py` ve `similarity.py` bunların çoğunu kontrol eder.

| # | Belirti | Dedektör / kontrol |
|---|---|---|
| 1 | Her parça piyanoyla başlar | `director.py portfolio`: açılış enstrümanı ≥ %40 → uyarı |
| 2 | Hep 4 akorluk döngü | `analyze_reference.py`: `akor_sayisi_farkli` ≤ 4 tüm parçada → uyarı |
| 3 | Her kadans fazla çözülmüş | Kural 25/40 kullanımı; son akor sınıfı dağılımı |
| 4 | Velocity düz | `lint_midi.py`: FLAT_VELOCITY |
| 5 | Yoğunluk sabit | `measure.py`: `energy_curve_range_db` < 8 dB → uyarı; intent gerilim eğrisi max−min < 5 |
| 6 | Hep aynı tonlar / tempo | Portföy kotası: aynı tonalite ≤ 3; tempo ±3 BPM + aynı tonalite uyarısı |
| 7 | Tam grid, insan yok | `lint_midi.py --stage humanized`: TOO_QUANTIZED |
| 8 | Aranje klişesi (her şey 8'in katında değişir) | Yapı sınırları (`yapi_sinirlari_vurus`) 8/16 katı oranı > %90 → uyarı |
| 9 | Kural şişmesi (her parçaya 12 kural) | director: birincil kural 4-6; `usage` raporu |
| 10 | Homojen parçalar | `similarity.py`: 5 ölçütten ≥ 3 |
| 11 | Sahte çeşitlilik (sadece enstrüman değişir, form aynı) | Form haritası (bölüm uzunlukları) portföyde aynı kalıp → eleştirmen kontrolü |
| 12 | Melodi sabit aralıkta dolaşır, kontur düz | Cilt 7 kontur/aralık histogramı ölçütleri |
| 13 | Miks: bas çamuru, tiz sertliği | `measure.py` bant yüzdeleri + piyano bus 4 kHz |
| 14 | Loop dikişinde tık/kopukluk | Faz 2 loop test aracı (`make_loop.py`): başa sarma korelasyonu |
| 15 | Uydurma kesinlik (kaynaksız sayı) | Güvenilirlik etiketi zorunluluğu |
| 16 | Ardışık tını tekrarı & dar palet (ardışık parçaların aynı açılış enstrümanı ve %50+ örtüşen kadroyla çıkması) | `director.py portfolio`: ardışık aynı açılış enstrümanı → ERROR; ardışık kadro Jaccard > 0.50 → ERROR/WARN; `similarity.py` palet örtüşmesi |
| 17 | Kesintisiz pad duvarı & nefessiz başrol (tek enstrümanın %65+ süre durmadan dönmesi veya synth pad'in %85+ süre duvar gibi akması) | `lint_midi.py --max-lead-activity 0.65` (`LEAD_OVERUSE`) + `REPETITIVE_LOOP` (>16 ölçü birebir döngü); `measure.py --pad-stem` (`PAD_WALL` > %85) |
| 18 | Monoton tempo & ölçü kümelenmesi (ardışık parçaların hem yakın BPM'de `|ΔBPM| <= 6` hem aynı ölçüde kalması) | `director.py portfolio`: ardışık `|ΔBPM| <= 6` + aynı ölçü → ERROR/WARN; `similarity.py` tempo+ölçü yakınlığı |

Yeni hata görürsen buraya satır ekle ve mümkünse dedektör yaz.

# CİLT 2 — Aranje ve Ritim

> **Faz:** 1 · **Bağımlılık:** Faz 0 (`tools/midiio.py`, `tools/director.py`) + Cilt 7 & Cilt 1
> **Sıfır taklit:** Tüm ilkeler soyut ritim matematiği, metrik disonans (Krebs), gerilim eğrisi mimarisi ve eksiltmeli/katmanlı aranje kuramına dayanır. Her sayısal değer güvenilirlik etiketi taşır (`ölçüldü`, `teorik`, `sezgisel`).
> **İlgili kurallar:** Kural 1, 2, 3, 6, 7, 8, 9, 11, 12, 14, 15, 22, 23, 29. (Kurallar işlendikçe ilgili reçete bağlantıları ve ölçüm sonuçları genişletilir.)

---

## 1. Ritim Matematiği: Grid, Swing, Poliritim, Hemiola ve Metrik Kırılma

### 1.1 Metrik Izgara ve Swing Oranı
Standart MIDI çözünürlüğünde (`PPQ = 480`, `ölçüldü` `tools/midiio.py`) bir dörtlük vuruş 480 tick'tir:
- Sekizlik = `240 tick`, onaltılık = `120 tick`, sekizlik üçleme = `160 tick`, otuzikilik = `60 tick` (`teorik`).
- **Swing oranı ($r$) ve yüzdesi ($s\%$):** İki ardışık alt-bölümün (genellikle sekizlik veya onaltılık) süre oranı $r = d_1 / d_2$ veya zayıf vuruşun konum yüzdesi $s = \frac{d_1}{d_1 + d_2} \times 100$ olarak ifade edilir (`teorik` — Nature *Scientific Reports* 2019; Frontiers in Psychology 2015; Mslinn):
  - **1:1 (%50.0):** Tam düz (straight) ızgara (`teorik`).
  - **3:2 (%60.0):** Hafif gevşek salınım; orta tempolarda (85–110 BPM) modern groove için doğal esneklik (`teorik` / `sezgisel`).
  - **2:1 (%66.7):** Tam üçleme (triplet) swing (`teorik`).
  - **3:1 (%75.0):** Noktalı sekizlik + onaltılık; yavaş tempolarda keskin itki (`teorik`).
  - **Tempo bağımlılığı:** Ampirik ölçümlerde tempo arttıkça doğal swing oranı $r$ düşer (yüksek tempolarda %67'den %55–%60'a yaklaşır); buna karşın swing oranının ölçüden ölçüye tutarlı kalması "groove" algısını güçlendirir (`teorik` — Friberg & Sundström 2002; Nature *Scientific Reports* 2019).

### 1.2 Poliritim ve Polimetre Periyot Matematiği (Kural 23)
Harald Krebs'in **metrik disonans** sınıflamasına göre iki temel mekanizma vardır (`teorik` — Open Music Theory *Metrical Dissonance*; AFG Music):
1. **Gruplama disonansı (Grouping dissonance, $G_{a/b}$):** Aynı temel alt-bölümü (pulse) paylaşan iki katmanın farklı uzunluklarda ($a$ ve $b$) döngüler oluşturması (polimetre) veya aynı süreyi farklı eşit parçalara bölmesi (poliritim, örn. `3:2`, `4:3`, `5:4`).
2. **Kaydırma disonansı (Displacement dissonance, $D_{x+k}$):** Aynı döngü uzunluğuna sahip katmanın $k$ alt-bölüm erken/geç başlatılması (senkop / ofset, Kural 6).

**Yeniden Hizalanma Periyodu (EKOK / LCM Formülü — `teorik`):**
İki ritmik katman ($a$ ve $b$ alt-bölüm uzunluğunda) ortak başlangıç vuruşunda (`t = 0`) başladıktan sonra ilk kez tekrar şu alt-bölüm sayısında buluşur:
$$P_{\text{hizalanma}} = \text{EKOK}(a, b) = \frac{a \cdot b}{\text{EBOB}(a, b)}$$

| Çarpışma | Tür | EKOK (pulse) | `4/4` Onaltılık (16/ölçü) İçinde Tam Dönüş | Kullanım Notu |
|---|---|---|---|---|
| **3:2 (Hemiola)** | Poliritim / $G_{3/2}$ | 6 | 1.5 vuruş (veya 2 ölçü `3/4` = 3×2 vuruş) | En doğal ivme; kadans öncesi güçlü çekiş |
| **4:3** | Poliritim / $G_{4/3}$ | 12 | 3 dörtlük vuruş (4/4'te 3/4 ölçüde döner) | Yoğun ileri sürüş; 4 ölçüde bir tam bar kilidi |
| **5:4** | Poliritim / Polimetre | 20 | 5 dörtlük vuruş (5/4'lük kayma; 4/4'te 5 ölçü) | Hipnotik döngü (**Kural 23** çekirdeği) |
| **7:4** | Polimetre | 28 | 7 vuruş (4/4'te 7 ölçüde hizalanır) | Uzun sinematik gelişme; 16 ölçü içinde 2 tam faz |
| **3+3+2 (Tresillo)** | Eklemeli / $G_{3/4}$ | 8 (kısmi) | 1/2 veya 1 ölçüde zorunlu hizalanma (`{0,3,6}`) | Düşük bilişsel yük, yüksek groove (**Kural 6**) |

### 1.3 Hemiola ve Tek Ölçülük Metrik Kırılma (Kural 29)
- **Hemiola (`3:2`):** İki `3/4` ölçüsündeki 6 vuruşun `3+3` yerine `2+2+2` olarak vurgulanması (veya `6/8` içinde üç adet dörtlük hissi); metrik beklentiyi bozmadan geçici ağırlık kayması yaratır (`teorik` — Open Music Theory *Metrical Dissonance*).
- **Tek Ölçülük Metrik Kırılma (Kural 29):** Sürekli `4/4` (4 vuruş = `1920 tick`) akışı içinde tek bir ölçünün **`3/4` (1440 tick)**, **`5/4` (2400 tick)**, **`7/8` (1680 tick)** veya **`9/8` (2160 tick)** olarak kırılıp hemen sonraki ölçüde `4/4`'e dönmesi. Parça başına **en fazla 1 kez / 8–16 ölçü** bütçesiyle (`RULES/CONFLICTS.md`) kullanılmalıdır; aynı bölümde Kural 1 (zaman takılması) veya Kural 23 (poliritim) ile birleşirse ritim okunamaz hale gelir (`soft` çakışma).
- **Yarı Hız Kırılması (Half-Time, Kural 8):** Temel BPM sabit kalırken (veya davul/bas ızgarası 2× genişletilerek) trampet/aksan vuruşunun `2. ve 4.` vuruşlardan yalnızca **`3.` vuruşa** çekilmesi. Algılanan tempo yarıya düşer, ağırlık ve devasalık artar (`teorik`). Kural 31 (tempo haritası eğrisi) ile aynı bölümde kullanılmamalıdır (`soft` çakışma).

**Ne zaman yanlış olur:**
- Polimetre EKOK periyodu bölüm uzunluğundan çok uzunsa (ör. 8 ölçülük bölümde 27:16 çarpışması) dinleyici hiçbir zaman çözüm/hizalanma noktasına ulaşamaz; yalnızca "hatalı zamanlama" algılar (`teorik` — AFG Music).
- Metrik kırılma (`3/4` veya `7/8`) her 2 ölçüde bir tekrarlansa kırılma olmaktan çıkar ve yeni sabit ölçüye dönüşür; sürpriz etkisini kaybeder (`sezgisel`).

---

## 2. Form Kırılma Teknikleri ve Gerilim Eğrisi Şablonları

`tools/director.py` her parçada `gerilim_egrisi` alanını `0–10` ölçeğinde denetler ve $\max(\text{gerilim}) - \min(\text{gerilim}) \ge 5$ koşulunu arar (`ölçüldü`, `FAILURE_MODES #5`). `tools/measure.py` tarafında ses düzeyindeki karşılığı `energy_curve_range_db >= 8 dB`'dir (`ölçüldü`, `FAILURE_MODES #5`).

### 2.1 Temel Gerilim Eğrisi Şablonları (`sezgisel` tasarım şablonları)
| Şablon | Bölüm Gerilim Profili (`0–10`) | İdeal Kural Çiftleri | Duygusal Yay |
|---|---|---|---|
| **Klasik Tek Doruk (Ark)** | `2 → 4 → 6 → (2 vakum) → 9 → 3 → 1` | Kural 15, 20, 2+7, 22 | Yavaş inşa, nefes tutma, patlama, soyulma |
| **Çift Dalga (Dramatik Ark)** | `3 → 7 → 4 → 8 → (1 vakum) → 10 → 2` | Kural 14, 8, 2+7, 11, 40 | İlk sahte zirve, çöküş, gerçek doruk, çözüm |
| **Sahte Açılış + Kırılma** | `2 (lo-fi) → 6 → 5 → 9 → 3` | Kural 15, 3, 6, 12, 25 | İlk 6–8 ölçüde yanıltıcı samimiyet, ani ölçek büyümesi |
| **Oyun Keşif Loop'u** | `2 → 4 → 6 → 3 → (sus2 dikiş → 2)` | Kural 3, 9, 20, 25 (22/31/40 YASAK) | Düşük yorgunluk, görünmez başa sarma |
| **Oyun Çatışma / Gerilim Loop'u** | `5 → 7 → 9 → 6 → (ostinato dikiş → 5)` | Kural 1, 6, 23, 29, 8 | Yüksek plato, mikro-kırılmalarla canlılık |

### 2.2 Negatif Alan, Sessizlik ve Beklenti Ekonomisi (Kural 2, 7, 11)
Sessizlik ve eksiltme (negative space), uyaranın kesilmesi yoluyla bilişsel dikkati sıfırlar ve sonraki sesin algılanan gürlüğünü psikolojik olarak büyütür (`teorik` — Schulz Audio; Everything Is Noise; Jaworski 1997 *temporal vs spatial silence*):
- **Geçici sessizlik (Temporal silence — Kural 2 Ön-Patlama Vakumu):** Doruk (Kural 7) hemen öncesinde **0.5–2 vuruş (veya 1 ölçü)** boyunca tüm alt/ritmik katmanların ani kesilip yalnızca ince bir reverb kuyruğu veya tersine çevrilmiş yükselişin (Kural 12) bırakılması. Parça başına **≤ 2** bütçe (`RULES/CONFLICTS.md`).
- **Mekânsal/Yapısal sessizlik (Spatial silence — Kural 11 Çıkarma Yöntemi):** Doruk anında yeni enstrüman eklemek yerine 1–2 temel katmanı (örn. davul + bas veya tüm akorları) çekip çıplak melodi/vuruş bırakarak "boşlukla zirve" yaratmak (`CONSTRAINTS #16`).
- **Kademeli Katman Soyma (Kural 22):** Outro'da her 2–4 ölçüde bir izi eksilterek çözülme; Kural 11'in doruk şokundan farklıdır ve `loop_modu: uygun_degil` olarak yalnızca lineer kapanışlarda kullanılır (`RULES/CONFLICTS.md`).

---

## 3. Katman Ekle / Çıkar Stratejileri (Eksiltmeli ve Eklemeli Aranje)

Ableton *Making Music* eksiltmeli aranje yaklaşımı ile geleneksel eklemeli orkestrasyonun birleşimi (`teorik` — Making Music by Ableton; Schulz Audio):
1. **Dört Fonksiyonel Rol Kuralı:** Herhangi bir anda eşzamanlı aktif rol sayısı ideal olarak **3–4 rol** ile sınırlıdır: (1) **Temel/Bas**, (2) **Ritim/Nabız**, (3) **Armoni/Doku**, (4) **Ön Plan/Melodi** (`sezgisel`). Aynı frekans bandında iki bağımsız ön-plan rolü çarpıştırılmaz (**Kural 9 ↔ 16** ve **16 ↔ 26** `soft` çakışması).
2. **Dikey Kontrast (Kural 3):** Orta bandı (300–1200 Hz) bilinçli boş bırakıp çok ağır bir alt gövde (Sub/Bas < 120 Hz) ile kırılgan, ince bir üst melodi (1.5–4 kHz) çarpıştırmak maksimum derinlik ve netlik üretir.
3. **Bölüm Geçişlerinde "1 Çıkar, 1 Ekle" Prensibi:** Yeni bölüme geçerken yalnızca üst üste iz yığmak yerine önceki bölümün doku katmanını çıkarıp yeni ritim/renk katmanını sokmak miks headroom'unu korur ve `energy_curve_range_db` dinamik kontrastını canlı tutar (`sezgisel`).
4. **Tersine Çevrilmiş Geçişler (Kural 12):** Bir sonraki bölümün ilk akorunun/notasının kısa reverb kuyruğunu ters çevirip (`reverse reverb swell`, ~1–2 ölçü) bölüm sınırına yapıştırmak, ek enstrüman kalabalığı yaratmadan pürüzsüz beklenti köprüsü kurar (`teorik`).

---

## 4. Kural ↔ Bölüm Eşleme Matrisi (Faz 1–3 Referansı)

Aşağıdaki eşleme, `intents/*.json` tasarlanırken her kuralın en doğal çalıştığı form bölümünü ve bütçe sınırlarını özetler (`RULES/CONFLICTS.md` ve `tools/director.py` ile senkronize):

| Bölüm İşlevi | Önerilen Kurallar (Faz 1) | Bütçe / Kısıt |
|---|---|---|
| **Açılış / Giriş (Intro)** | Kural 15 (Sahte giriş), Kural 3 (Sub+kırılgan melodi), Kural 20 (Pedal bas) | `14 + 15 ≤ 2` / parça; Kural 15 `kapsam: lineer` |
| **Sergileme (A)** | Kural 1 (Ostinato), Kural 6 (Negatif ritim/senkop), Kural 9 (Soru-cevap), Kural 28 (Ters yönlü) | Kural 9 ↔ 16 aynı kadroda çakışır |
| **Gelişme / Köprü (B)** | Kural 10 (Oktav/tessitura), Kural 16 (Kontra-melodi), Kural 20 (Reharmonizasyon), Kural 23 (Poliritim), Kural 24 (Kromatik medyant), Kural 26 (Heterofoni), Kural 27 (Kanon), Kural 29 (Tek ölçülük metrik kırılma) | Kural 29 ≤ 1 / 8–16 ölçü; 29 ↔ 1 ve 29 ↔ 23 `soft` çakışma |
| **Ön-Doruk Geçişi** | Kural 2 (Ön-patlama vakumu), Kural 12 (Tersine geçiş) | Kural 2 ≤ 2 / parça ve Kural 7'nin hemen önüne bağlanır |
| **Doruk (C)** | Kural 7 (Dinamik uçurum), Kural 8 (Yarı hız kırılması), Kural 11 (Çıkarma ile doruk), Kural 14 (Çok perdeli ark) | Kural 7 ≤ 2 / parça; 11 ≠ 22 |
| **Kapanış / Loop Dikişi (D / Outro)** | Lineer: Kural 22 (Kademeli soyma), Kural 25 (Asılı kapanış), Kural 40 (Faz 3) · Oyun Loop: Yalnızca Kural 25 | Kural 22 `loop_modu: uygun_degil` (`LOOP_UNSAFE`) |

---

## 5. Gerçek Müzikte Gözlem ve Kural Güncelleme Günlüğü

Faz 1.4 kulak paketi (`lab/ears_phase1.md`, 11 portföy parçası) ve Faz 1.14–1.27 kural reçetelerinden doğrulanmış temel bulgular (`ölçüldü`):

- **Dinamik Uçurum & Vakum (Kural 2 & 7):** `t11` (LRA `13.82 LU`) 1:45–2:03 çöküşünden 2:09 doruğuna ~40 dB dinamik uçurumla Kural 7 ve Kural 14'ü doğrular. Reçete testlerinde `recipes/rule_02.py` vakumu `-87.06 dB` derinliğe indirip sonrası `+14.37 dB` sıçramış, `recipes/rule_07.py` ardışık ölçüde `+19.8 dB` sıçrama ve `-1.29 dBTP` tepe güvenliği vermiştir.
- **Sahte Açılış & Eksiltme (Kural 11, 15, 22):** `t04` 0:00–0:18 dar açılış → tam ansambl patlamasıyla Kural 15'i, `t08` doruk anında enstrüman çekme ile Kural 11'i doğrulamıştır. `recipes/rule_15.py` girişte `1` aktif bant (`lowmid %99.999`) → açılımda `5` aktif bant ölçmüş; `recipes/rule_11.py` doruk eksiltmesinde `-14.3 dB` ani düşüş ve `recipes/rule_22.py` outro'da 4→3→2→1 kademeli iz soyması (`loop_modu: uygun_degil`) üretmiştir.
- **Ritim, Poliritim & Metrik Kırılma (Kural 1, 6, 8, 23, 29):** `recipes/rule_01.py` hipnotik ostinato + tek ölçülük mikro-takılma, `recipes/rule_06.py` %68.8 off-beat tresillo negatif ritim, `recipes/rule_08.py` yarı-hız snare 3. vuruş kaydırması, `recipes/rule_23.py` 5:4 polimetresinde `EKOK(5,4) = 20` onaltılıkta tam yeniden hizalanma (`hizalanma_hatasi = 0 tick`) ve `recipes/rule_29.py` SMF `FF 58` ile `4/4 → 3/4 → 4/4` (`@0, @7680, @9120`) tek ölçülük metrik kırılma üretip `lint_midi` 0 hata ile geçmiştir.
- **Spektral & Diyalog Kontrastı (Kural 3, 9, 12, 14):** `recipes/rule_03.py` orta bandı `%0.001`'e indirip sub (`low140 S/M = -77.29 dB`) + üst melodi (`%20.66`) kontrastı, `recipes/rule_09.py` `%0.0` örtüşmeli Flüt↔Klarnet soru-cevap, `recipes/rule_12.py` 8 pencerede monoton yükselen ters yankı (`0.86 ms` hedef hizalama) ve `recipes/rule_14.py` `C minor → C major` 19.1 dB ara çukurlu çift doruk arkı doğrulamıştır.

---

## 6. Kaynakça

- https://viva.pressbooks.pub/openmusictheory/chapter/metrical-dissonance · Krebs gruplama/kaydırma metrik disonansı, hemiola (3:2), tresillo ve EKOK (LCM) yeniden hizalanma matematiği · erişim: 2026-11-25 · teorik
- https://viva.pressbooks.pub/openmusictheory/chapter/twentieth-century-rhythmic-techniques · Polimetre ve metrik modülasyon teknikleri · erişim: 2026-11-25 · teorik
- https://afgmusic.allfrontierglobal.com/rhythm/polymeter-and-polyrhythm · Polimetre vs poliritim, hemiola 3:2 ve EKOK (LCM) hizalanma sınırları · erişim: 2026-11-25 · teorik
- https://www.nature.com/articles/s41598-019-55981-3 · Swing oranı (1:1–3:1), tempo bağımlılığı ve mikro-zamanlama sapmalarının groove algısına etkisi (*Scientific Reports*) · erişim: 2026-11-25 · teorik
- https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2015.01232/full · Swing ve funk ızgaralarında mikro-zamanlama ve metronomik swing oranı (Friberg & Sundström referansı) · erişim: 2026-11-25 · teorik
- https://www.mslinn.com/av_studio/microtiming.html · DAW swing yüzdeleri (%50 düz, %62 gevşek, %66.7 tam üçleme) · erişim: 2026-11-25 · teorik
- https://jackashley.co.uk/2020/08/12/microtiming · Düz, üçleme, gecikmeli ve ters (reverse) swing yüzdeleri (%25–%75) · erişim: 2026-11-25 · teorik
- https://en.wikipedia.org/wiki/Swing_time · Swing oran yaklaşımları (1:1, 3:2, 2:1, 3:1) · erişim: 2026-11-25 · teorik
- https://en.wikipedia.org/wiki/Tresillo_(rhythm) · Tresillo (3+3+2) bölünmeli vs eklemeli ritim yorumu ve habanera/hemiola bağıntısı · erişim: 2026-11-25 · teorik
- https://makingmusic.ableton.com/arranging-as-a-subtractive-process · Eksiltmeli aranje (subtractive arrangement) ve zaman çizelgesinde yontma stratejisi · erişim: 2026-11-25 · teorik
- https://schulz.audio/blog/the-role-of-silence-and-negative-space-in-music-production · Sessizlik, negatif alan ve dinamik kontrast ile aranje netliği · erişim: 2026-11-25 · teorik
- https://everythingisnoise.net/features/the-use-of-negative-space-in-music · Geçici sessizlik (gerilim/beklenti) ve mekânsal sessizlik (nefes/çözülme) ayrımı · erişim: 2026-11-25 · teorik

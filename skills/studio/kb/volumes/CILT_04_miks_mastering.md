# Cilt 4 — Psikoakustik Miks, Mastering ve Oyun Ses Entegrasyonu

> **Faz:** 2 (Adım 2.2) · **Güncelleme:** 2026-11-25 · **Kapsam:** Psikoakustik temeller (kritik bantlar, işitsel maskeleme, ISO 226 eşit-gürlük eğrileri, kayıp temel frekans), gain staging ve bus mimarisi, Mid/Side ve dinamik stereo alan (Kural 17 & 38), paralel doygunluk ve NY sıkıştırma (Kural 33), harmonik overton zenginleştirme (Kural 36), reverb derinlik sahnelemesi ve ducking (Kural 37 & 39), ITU-R BS.1770 / EBU R128 / Tech 3342 mastering hedefleri, **oyun entegrasyonu ve dikişsiz loop** (wrap-around reverb kuyruğu, Ogg Vorbis true peak taşması, Unity `PlayScheduled`/`dspTime`, adaptif katmanlar, mobil hoparlör uyumu).
> **Güvenilirlik ilkesi:** Her sayı `ölçüldü`, `teorik` veya `sezgisel` etiketi taşır.
> **Sıfır taklit:** Hiçbir sanatçı, grup, parça, yapımcı veya oyun adı içermez.

---

## 1. Psikoakustik Temeller

### 1.1 Kritik Bantlar (Bark Ölçeği) ve İşitsel Maskeleme
İnsan kokleası baziler zar boyunca frekansları yaklaşık **24 kritik bant** (Bark ölçeği: 1. Bark `0–100 Hz`, 24. Bark `>10 kHz`) halinde çözer (`teorik`). İki ses aynı kritik banda düştüğünde daha güçlü olanı zayıf olanın işitme eşiğini yükseltir (**eşzamanlı maskeleme**, `teorik`).
- **Yukarı yönlü maskeleme asimetrisi (Upward Spread of Masking):** Baziler zarın titreşim mekaniği gereği düşük frekanslı güçlü sesler, kendilerinden yüksek frekansları çok kolay maskeler; tersi (yüksek sesin alçağı maskelemesi) çok daha zayıftır (`teorik`). Pratik sonuç: gereksiz `80–250 Hz` bas/alt-orta birikimi yalnızca bası değil, tüm orta-üst melodi netliğini (500–2000 Hz) yutar.
- **Zamansal maskeleme:** Güçlü bir geçici darbe kendisinden hemen sonraki (`~50–200 ms`, forward masking) ve hemen önceki (`~5–20 ms`, backward masking) zayıf ayrıntıları örter (`teorik`). Pre-delay (Kural 37) ve atak kontrastı (Kural 35) bu eşiği yönetir.

### 1.2 Eşit-Gürlük Eğrileri (Fletcher–Munson / ISO 226)
İnsan kulağı `1–5 kHz` (insan konuşması/varlık bölgesi) aralığında en yüksek duyarlılığa sahipken, düşük (`<100 Hz`) ve uç tiz (`>10 kHz`) frekanslarda özellikle düşük dinleme seviyelerinde (`40–60 phon`) çok daha az duyarlıdır (`teorik`, ISO 226:2003).
- **Miks sonucu:** Düşük sesle dinleyen bir oyuncunun (gece / telefon / laptop) bası hâlâ hissetmesi için sub-bası abartmak yerine `120–300 Hz` harmonik gövde (Kural 19 & 36) desteklenir; miks kararları tek bir yüksek ses seviyesinde değil, hem orta (~75 dB SPL) hem düşük seviyede kontrol edilir (`teorik`).

### 1.3 Kayıp Temel Frekans (Missing Fundamental / Virtual Pitch — Kural 36)
Temel frekansı $f_0$ (ör. `55 Hz`, A1) fiziksel olarak hoparlörden çıkamayan bir bas notasında, tam sayı harmonikleri $2f_0$ (`110 Hz`), $3f_0$ (`165 Hz`) ve $4f_0$ (`220 Hz`) mevcutsa beyin harmonikler arasındaki ortak farktan ($\Delta f = 55\text{ Hz}$) temel perdeyi **sanal olarak yeniden kurar** (`teorik`, Moore).
- **2. (çift) vs. 3. (tek) harmonik:** Çift harmonikler ($2f_0$, oktav) sıcak ve uyumlu dolgunluk eklerken; tek harmonikler ($3f_0$, oktav+beşli) küçük hoparlörlerde daha güçlü kesicilik ve odak sağlar (`teorik`).
- **Kural 36 reçete sınırı:** Harmonik zenginleştirme paralel yüksek geçiren (`70–100 Hz HPF`, 24 dB/okt) yardımcı kanalda bas/sub'a uygulanır; `Piano Bus` kesinlikle hariç tutulur (`hf_above_4k_pct ≤ %0.05` korunur, `ölçüldü`, `recipes/rule_36.py`).

---

## 2. Gain Staging ve Sabit Bus Mimarisi

### 2.1 -18 dBFS RMS Kalibrasyon ve Yüzer Noktalı Headroom
REAPER 7.86 iç sinyal yolu 64-bit floating-point olduğu için ara bus'larda 0 dBFS geçilmesi tek başına kırpma yapmaz; ancak analog-modellemeli eklentiler (`CHOWTapeModel`, `TAL-U-No-62` çıkış, doğrusal olmayan kompresörler) tipik olarak **`-18 dBFS RMS ≈ 0 dBVU`** çalışma noktasına kalibre edilmiştir (`teorik`).

| Aşama | Hedef Seviye | Etiket | Neden |
|---|---|---|---|
| Enstrüman izleri (SFZ / VSTi) | `-18 … -15 dBFS` RMS, tepeler `-12 … -6 dBFS` | `teorik` | Analog-modellemeli eklentilerde öngörülebilir doygunluk noktası |
| Alt-miks bus'ları (7 ana bus) | Tepeler `-6 … -3 dBFS` | `teorik` | Master zincirine girmeden önce rahat headroom |
| Master (Limiter öncesi) | Tepeler `-6 … -3 dBFS` | `teorik` | `ReaComp` glue 1–3 dB GR + `ReaLimit` temiz tepe kontrolü |
| Master (Limiter çıkışı) | `≤ -1.00 dBTP` (oyun OGG öncesi **`≤ -1.50 dBTP`**) | `ölçüldü` / `teorik` | DAC ve kayıplı Ogg Vorbis encode sonrası inter-sample peak taşmasını önleme |

### 2.2 Sabit Şablon Bus Haritası (`templates/base_project.RPP`, `ölçüldü`)
`tools/build_base_rpp.py` tarafından üretilen 7 ana bus + 4 return izi (`ölçüldü`):
1. `Drums/Perc` (`Drums`, `Percussion`)
2. `Bass` (`Sub Bass` + `Mid Bass` ayrı — Kural 19 & 38 uyumu)
3. `Piano Bus` (`Piano` — `70 Hz` HPF + `3.6 kHz` keçe yumuşatma rafı; `hf_above_4k_pct ≤ %0.05` **yalnızca bu bus'ta** ölçülür, `ölçüldü`)
4. `Strings/Orch` (`Violin`, `Viola`, `Cello`, `Contrabass`, `Flute`, `Oboe`, `Clarinet`, `Harp`, `Marimba`)
5. `Synth/Pad` (`Analog Pad` — Kural 21/5/18 parlak sentez içeriği burada izoledir)
6. `FX/EarCandy` (`FX` — Kural 13 `-24 dB` stereo hayalet katmanlar)
7. `Melody Bus` (`Melody` — Kural 37/39 ön plan pre-delay ve reverb ducking anahtarı)
8. **4 Return:** `Reverb A (Short)` (`220 Hz` HPF), `Reverb B (Long Pre-Delay)` (`250 Hz` HPF), `Parallel Tape` (`CHOWTapeModel`, `drywet=100.0`, `drive=0.35`, `sat=0.28`), `NY Compression` (`ReaComp`, hızlı atak + yüksek oran).

---

## 3. Mid/Side, Mono Uyumu ve Dinamik Alan (Kural 38 & 17)

### 3.1 Stereo Korelasyon ve Mono Toplama Matematiği
Sol ($L$) ve sağ ($R$) kanallar arasındaki faz uyumu Pearson korelasyonu $r \in [-1, +1]$ ve mono toplama kaybı (mono fold loss) ile ölçülür (`teorik`, `tools/measure.py`):

$$M = \frac{L + R}{2}, \quad S = \frac{L - R}{2}, \quad \text{MonoFoldLoss}_{\text{dB}} = 10 \log_{10}\!\left(\frac{\overline{M^2}}{(\overline{L^2} + \overline{R^2})/2}\right)$$

- **$r = +1.0$:** Tam mono (`MonoFoldLoss = 0.0 dB`).
- **$r \in [+0.4, +0.9]$:** Sağlıklı ticari stereo aralık; AES mono kontrol önerileriyle uyumlu (`teorik`).
- **$r < 0.0$:** Ters faz baskınlığı; telefon/mono hoparlörde ses incelir veya silinir (`teorik`).
- **Backlog B3 Bulgusu (`lab/baseline.json`, `ölçüldü`):** Mevcut 11 Reaper baseline parçasında medyan `mono_fold_loss_db = -1.55 dB` (en kötü `-2.49 dB`), medyan `stereo_correlation = +0.40` (min `+0.13`) ölçülmüştür. Bunun başlıca kaynağı yüksek genişlikli pad/chorus ve düşük kesimsiz reverb return'leridir; çözüm olarak (a) Kural 38 (`180 Hz` Side HPF, `low140_side_to_mid_db ≤ -20 dB`), (b) Reverb return'lere `220–250 Hz` HPF (`base_project.RPP`'de yerleşik, `ölçüldü`) ve (c) pad chorus/genişlik otomasyonunda korelasyon `≥ +0.30` tabanı uygulanır (`ölçüldü`).

### 3.2 Dinamik Alan Daraltma ve Genişletme (Kural 17)
Geçiş veya doruk öncesinde `140 Hz` üstü yan kanal (`Side`) kademeli olarak daraltılır (ör. `Side gain = 0.15…0.30`, neredeyse mono odak), ardından doruk girişinde `1–4 ölçü` içinde tam genişliğe (`Side gain = 1.0…1.35`) açılarak "uzay patlaması" hissi üretilir (`teorik`, `recipes/rule_17.py`).
- **HARD Çakışma (`RULES/CONFLICTS.md`):** Kural 17 **asla** `140 Hz` altına dokunmaz; Kural 38 daima Kural 17'den SONRA çalışır ve `low140_side_to_mid_db ≤ -20 dB` garantisini kilitler (`ölçüldü`).

---

## 4. Paralel Bant Doygunluğu ve New York Sıkıştırma (Kural 33)

Seri sıkıştırma yüksek oranla (`8:1–12:1`) uygulandığında geçici tepeleri (transients) ezer ve parçayı cansızlaştırır (`teorik`). **Paralel (New York) sıkıştırma + bant doygunluğu**, kuru sinyalin geçici tepelerini dokunulmadan bırakırken paralel kolda yüksek oranlı sıkıştırma (`6–12 dB GR`, hızlı atak `1–5 ms`, orta salım `80–150 ms`) + `CHOWTapeModel` doygunluğunu kuru sinyalin **`-12 … -6 dB`** altında harmanlar (`teorik`, `recipes/rule_33.py`).
- **Yukarı yönlü sıkıştırma etkisi (Upward Compression):** Zayıf ayrıntılar ve gövde yukarı taşınır; kulak yüksek tepelerin bastırılmasına hassasken sessiz gövdenin yükseltilmesini doğal ve "yoğun" algılar (`teorik`).
- **Kabul sınırları (`RULES/rule_33.yaml`):** `crest_factor_db` düşüşü `≤ 4.0 dB` (geçici tepeler ölmemeli) ve `true_peak_dbtp ≤ -1.0 dBTP` (`ölçüldü`).
- **Yasak:** Sub-bas (<100 Hz) paralel ezme/doygunluk koluna yüksek seviyede gönderilmemeli (`100 Hz` HPF paralel send öncesi) ve Kural 7 dinamik uçurum bölümünde paralel return otomasyonla kapatılmalıdır (`teorik`).

---

## 5. Reverb Derinlik Sahnelemesi ve Dinamik Ducking (Kural 37 & 39)

### 5.1 Pre-Delay ve Öncelik (Haas / Precedence) Etkisi (Kural 37)
İnsan beyni `1–40 ms` içindeki yansımaları doğrudan sesle tek bir olay halinde kaynaştırır (**öncelik / Haas etkisi**); `~40–50 ms` üzerindeki gecikmede doğrudan sesi önde ve net, yankı kuyruğunu ise onun **arkasındaki mekan boyutu** olarak ayrıştırır (`teorik`).

| Rol | Pre-Delay (`ReaVerbate` indeks 5 `Delay`) | Algılanan Mesafe | Etiket |
|---|---|---|---|
| Ön plan solo / melodi / vurucu motif | **`45–75 ms`** (`Reverb B`) | Yakın, net, kuru atak korunur, arkasında büyük mekan | `teorik` / `ölçüldü` |
| Arka plan pad / atmosfer / koro yatağı | **`0–10 ms`** (`Reverb A/B`) | Uzak, mekana gömülü, ön planı maskelemez | `teorik` / `ölçüldü` |

- **Tempo tuzağı:** Pre-delay ritmik bir alt-bölüme (ör. 1/16 nota) tam denk gelip belirgin yankı (slapback) üretiyorsa 5–10 ms kaydırılır (`sezgisel`).

### 5.2 Dinamik Reverb Ducking (Kural 39)
Uzun kuyruklu bir reverb (`RT60 = 2.0–4.0 s`) yoğun cümleler sırasında notaların üstünü çamurlaştırır (`teorik`). Reverb return izinde `ReaVerbate` sonrasına yerleştirilen `ReaComp` (4-kanal yan zincir: `ch3-4` anahtar girişi `Melody Bus` veya kuru kaynaktan beslenir, `lab/vst3_params.json`, `ölçüldü`) nota çalarken yankıyı **`-3 … -8 dB`** bastırır; nota/cümle sustuğunda salım süresiyle (`120–300 ms`) yankı boşluğa doğru doğal biçimde açılır (`teorik`, `recipes/rule_39.py`).
- **Kural 37 ↔ 39 uyumu:** Ducking devredeyken pre-delay sabit tutulur; aksi hâlde zamanlama ve seviye modülasyonu birlikte pompalama/yüzen mekan hissi yaratır (`RULES/CONFLICTS.md`).

---

## 6. Mastering Standartları, Üst Frekans Bütçesi ve Hedef Zincir

### 6.1 ITU-R BS.1770-5, EBU R128 ve EBU Tech 3342
- **ITU-R BS.1770-5 (2023):** İki aşamalı **K-weighting** filtresi (1682 Hz +4 dB kafa-etkisi yüksek rafı + 38 Hz RLB yüksek geçiren), 400 ms bloklar, `-70 LUFS` mutlak + `-10 LU` göreli kapılama ile Integrated Loudness (`LUFS`/`LKFS`) ve en az **4x oversampling** (≥192 kHz @ 48 kHz) ile **True Peak (`dBTP`)** hesaplar (`teorik`; `tools/measure.py` içinde birebir uygulanmıştır, `ölçüldü`).
- **EBU R128 (v5.0, 2023):** Yayın hedefi `-23.0 LUFS` ve üretim tavanı **`-1.0 dBTP`** (±0.3 dB tolerans); kayıplı dağıtım codec'leri için daha fazla headroom (EBU Tech 3344 / `-1.5 … -2.0 dBTP`) önerir (`teorik`).
- **EBU Tech 3342 (LRA):** 3 saniyelik kısa-dönem pencereler, `-70 LUFS` mutlak ve `-20 LU` göreli kapılama sonrası **p95 − p10** farkı ile makro dinamik aralığı (`LU`) ölçer (`teorik`).
- **Proje Onaylı Baz Hedefleri (`TARGETS.json`, `ölçüldü`):**
  - `integrated_lufs`: **`-22.0 … -14.0 LUFS`** (Reaper p10–p90; stil/parça bazlı `--targets` ile esnek)
  - `lra_lu`: **`4.0 … 14.0 LU`**
  - `true_peak_dbtp`: **`≤ -1.00 dBTP`** (oyun OGG ihracı için limiter tavanı **`-1.50 dBTP`** önerilir — Backlog B2)

### 6.2 Backlog B2 & B5 Analizi (Baseline Taşması ve 4 kHz Bütçesi)
- **B2 — True Peak Taşması (`ölçüldü`):** Faz 0.3 baseline'ında 11 Reaper parçasının tamamı `-0.99 … -0.96 dBTP` ölçülerek `-1.00 dBTP` hedefini 0.01–0.04 dB aşmıştır (`sample_peak = -1.00 dBFS` fakat True Peak açık değil veya inter-sample peak taşmış). Çözüm: `ReaLimit`'te `TRUEPEAK=1` ve tavan `-1.05 dB` (oyun OGG ihracında `-1.50 dBTP`).
- **B5 — Üst Frekans Bütçesi (`ölçüldü`):** Baseline'da `hf_above_4k_pct = %0.002–%0.041` ve `air_>10k = %0.0` çıkması iki etkenin bileşimidir: (1) kasıtlı sıcak/keçeli piyano estetiği, (2) master'da agresif 4.5 kHz kesim rafı. Yeni sabit şablon (`base_project.RPP`) 3.6 kHz keçe rafını **Master'dan kaldırıp yalnızca `Piano Bus`'a** taşımıştır (`ölçüldü`). Böylece piyano sıcak kalırken yaylı/perküsyon/sentez havası (`4–12 kHz`) gereksiz yere boğulmaz.

### 6.3 Sabit Master Zinciri Sırası (`templates/base_project.RPP`, `ölçüldü`)
1. `JS: utility/KanakaMSEncoder1` → `VST: ReaEQ (Side ch2, 2×180 Hz HPF)` → `JS: utility/KanakaMS5` (Kural 38, daima tüm stereo efektlerden sonra)
2. `VST: ReaComp` (hafif glue: 1.5–2:1 oran, 20–30 ms atak, 1–2 dB GR)
3. `VST: ReaLimit` (`TRUEPEAK` aktif, tavan `-1.05 dBTP` müzik / `-1.50 dBTP` oyun OGG)
4. **Dither:** Yalnızca 16-bit WAV son çıktısında REAPER render dither (TPDF) açılır; 24-bit/32-bit float ara stem'lerde kapalıdır (`teorik`).

---

## 7. Oyun Entegrasyonu ve Dikişsiz Loop Mühendisliği

### 7.1 Reverb Kuyruğu Sarmalama (Wrap-Around / Folded Tail)
Son ölçüden taşan reverb/delay kuyruğunu kesmek dikişte yapay bir kopma, kesmeden başa sarmak ise ani sessizlik veya tıklama yaratır (`teorik`). İki endüstri standardı çözüm vardır:
1. **Tek Dosya Wrap-Around (`tools/make_loop.py`):** Parça loop süresinden daha uzun (`L + tail`) render alınır; `[L, L + tail]` kuyruk dilimi kesilip başlangıçtaki `[0, tail]` dilimine **overlap-add** ile toplanır (`y_loop[0:T] = x[0:T] + x[L:L+T]`, `teorik`). Dikiş noktasında (`son örnek → ilk örnek`) kısa eşit-güçlü veya doğrusal mikro-çapraz geçiş (`2–5 ms`, varsayılan `3 ms`) + DC ofset temizliği ile tık (click/pop) tamamen giderilir (`ölçüldü`, `tools/make_loop.py`).
   - *Dikkat:* İlk çalımda başlangıçta kuyruk duyulmasını istemeyen parçalarda `intro.ogg` (kuyruksuz açılış) + `loop.ogg` (wrap-around) çifti kullanılır (`teorik`).
2. **Çift-Sesli Dinamik Planlama (Dual-Voice):** Unity'de iki `AudioSource` dönüşümlü olarak `AudioSource.PlayScheduled(AudioSettings.dspTime)` ile çalınır; A sesi kuyruğunu doğal biçimde bitirirken B sesi tam ölçü sınırında sample-accurate devreye girer (`teorik`, Unity Scripting API).

### 7.2 Dikiş Kalitesi Ölçütleri (`tools/make_loop.py`, `ölçüldü`)
- **Süreksizlik / Tık Oranı (Seam Step):** `|y[-1] - y[0]|` genlik sıçraması ve 1. türev sıçraması; temiz bir dikişte `seam_jump_db < -30 dB` (veya RMS'e göre ani sıçrama yok, `ölçüldü`).
- **Dikiş Penceresi Korelasyonu ve Enerji Sürekliliği:** Loop sonu `[L - 50 ms, L]` ile başı `[0, 50 ms]` arasındaki RMS farkı ve sıfır-geçiş sürekliliği ölçülür (`ölçüldü`).

### 7.3 Ogg Vorbis Encode Sonrası True Peak Taşması
MP3 baş/son enkoder gecikme dolgusu (LAME padding) eklediği için dikişsiz oyun loop'larında **yasaktır**; standart formatlar **PCM WAV** veya **Ogg Vorbis (`.ogg`)**'tir (`teorik`).
- **Kayıplı codec inter-sample peak artışı:** Ogg Vorbis psikoakustik frekans katsayılarını nicemleyip yeniden kurduğunda dalga biçimi tepeleri **`+0.2 … +1.2 dBTP`** yükselebilir (`teorik`, Kevork Mastering / Mat Leffler-Schulman; bu makinede `soundfile` libvorbis testinde saf sinüste bile `+0.19 dB` sıçrama ölçüldü, `ölçüldü`).
- **Zorunlu doğrulama:** Her oyun loop'u WAV olarak `-1.50 dBTP` tavanla üretilir, ardından `measure.py --ogg` ile gerçek Ogg Vorbis encode→decode döngüsünden geçirilip `ogg_encode.true_peak_dbtp ≤ -1.00 dBTP` doğrulanır (`ölçüldü`).

### 7.4 Unity Adaptif Müzik Katmanları ve Mobil Hoparlör Çevirisi
- **Sample-accurate zamanlama:** `Update()` içinde `Time.deltaTime` veya `AudioSource.Play()` kare hızına (FPS) bağlı jitter yaratır; müzik katmanı geçişleri daima double hassasiyetli **`AudioSettings.dspTime`** ve **`AudioSource.PlayScheduled(nextEventTime)`** ile bir sonraki ölçü/vuruş sınırına kilitlenir (`teorik`, Unity Docs).
- **Dikey Katmanlama (Vertical Remix):** Tüm adaptif stem'ler (ör. `Bed`, `Rhythm`, `Tension`, `Melody`) aynı BPM, aynı örnek uzunluğu ve aynı loop noktasıyla dışa aktarılır; tümü senkron başlatılır ve oyun durumuna göre yalnızca `AudioMixer` hacim otomasyonuyla (`-80 dB ↔ 0 dB`, `0.5–2.0 s` yumuşak rampa) açılıp kapatılır (`teorik`).
- **Oyun Loop Modu Kuralları:** Faz 2'deki her kural kartı `loop_modu` (`uygun | dikkat | uygun_degil`) taşır: sabit durumlu miks/doku kuralları (4, 13, 19, 21, 33, 35, 36, 37, 38, 39) `uygun`; uzun doğrusal otomasyonlu kurallar (5, 17, 18, 34) dikiş öncesi başlangıç değerine dönmezse atlama yapacağı için `dikkat` olarak işaretlenir (`teorik`).
- **Mobil / Küçük Hoparlör Denetimi:** Telefon hoparlörleri `~150–250 Hz` altını fiziksel olarak veremez ve çoğu zaman mono (veya çok dar stereo) çalar (`teorik`). Bu nedenle: (1) `mono_fold_loss_db ≥ -1.5 dB` (Kural 38 + 17), (2) `150 Hz` HPF sonrası bas hattının 2./3. harmoniklerle algılanması (Kural 36 & 19), (3) `2–4 kHz` bölgesinde kulak yorucu sertliğin kontrolü zorunludur (`ölçüldü`).

---

## 8. Gerçek Müzikte Gözlem (Baseline & Faz 2 Kulak Paketi)

- **11 Parça Miks Profili (`lab/baseline.json`, `ölçüldü`):**
  - Integrated LUFS: `-21.93 / -17.89 / -13.96` (p10/med/p90) — dinamik ve nefes alan oyun/film aralığı.
  - LRA: `3.84 / 7.15 / 13.50 LU` (`t05` `3.48 LU` aşırı sıkışık, `t11` `13.82 LU` epik uçurum).
  - True Peak: `-0.99 … -0.96 dBTP` (B2 düzeltmesi gerekli: `-1.05` / OGG `-1.50 dBTP`).
  - Alt-frekans mono kilidi (`<140 Hz` S/M): medyan `-22.91 dB` (iyi), ancak p90 `-15.53 dB` (bazı parçalarda Kural 38 gevşemiş).
  - Mono fold loss: medyan `-1.55 dB`, p10 `-2.44 dB` (B3 iyileştirmesi: Reverb HPF + genişlik sınırı).
- **Faz 2 Miks Kulak Paketi:** Kural 17, 33, 36, 37, 39 ve `make_loop.py` OGG/dikiş ölçümlerinin ÖNCE/SONRA görsel ve sayısal değerlendirmesi `lab/ears_phase2.md` içindedir (`ölçüldü`).

---

## 9. Kaynakça (16 Benzersiz Doğrulanmış Kaynak)

1. https://www.itu.int/rec/R-REC-BS.1770 · ITU-R BS.1770-5 (2023): K-weighting, kapılamalı loudness ve 4x oversampling True Peak algoritması · erişim: 2026-11-25 · `teorik`
2. https://tech.ebu.ch/docs/r/r128.pdf · EBU R128: `-23 LUFS` yayın normalizasyonu, `-1 dBTP` üretim tavanı ve dağıtım headroom uyarısı · erişim: 2026-11-25 · `teorik`
3. https://tech.ebu.ch/docs/tech/tech3342.pdf · EBU Tech 3342: Loudness Range (LRA) 3 s pencere, `-20 LU` göreli kapı, p95−p10 hesabı · erişim: 2026-11-25 · `teorik`
4. https://www.dvbcontrol.com/guides/loudness-measurement · BS.1770 / EBU R128 / Tech 3342 parametre ve tolerans özet tablosu · erişim: 2026-11-25 · `teorik`
5. https://technav.ieee.org/topic/psychoacoustics · IEEE Psikoakustik özeti: ISO 226 eşit-gürlük eğrileri, kritik bantlar, maskeleme ve missing fundamental · erişim: 2026-11-25 · `teorik`
6. https://open.lib.umn.edu/sensationandperception/chapter/critical-bands-and-masking-draft · Kritik bantlar ve yukarı yönlü işitsel maskeleme asimetrisi · erişim: 2026-11-25 · `teorik`
7. https://www.math.ucdavis.edu/~saito/data/auditory/moore_psychoacoustics.pdf · B. C. J. Moore: Kayıp temel frekans (missing fundamental) ve maskeleme temelleri · erişim: 2026-11-25 · `teorik`
8. https://www.cochlea.eu/en/sound/psychoacoustics · ISO 226:2003 eşit-gürlük eğrileri ve kritik bant filtre bankası modeli · erişim: 2026-11-25 · `teorik`
9. https://orphiq.com/resources/gain-staging-explained · Kayıt, alt-miks ve master bus gain staging headroom aralıkları (`-12..-6 dBFS`) · erişim: 2026-11-25 · `teorik`
10. https://tools4music.com/tools/stereo-width-meter · Faz korelasyon ölçeri (`+0.4` üstü ticari hedef), AES mono uyumu ve 120–200 Hz Side HPF · erişim: 2026-11-25 · `teorik`
11. https://www.sonible.com/blog/stereo-to-mono · Stereo→mono toplama kaybı ve faz korelasyon yorumu · erişim: 2026-11-25 · `teorik`
12. https://slatedigital.com/parallel-compression-explained · Paralel (New York) sıkıştırma: 6–10 dB GR kolunu kuru sinyalin altında harmanlayarak geçici tepeleri koruma · erişim: 2026-11-25 · `teorik`
13. https://www.izotope.com/community/blog/reverb-pre-delay · Pre-delay ile ön-arka derinlik sahnelemesi ve orta-bant çamurlaşmasını önleme · erişim: 2026-11-25 · `teorik`
14. https://mastering.com/improve-reverb-with-sidechain-ducking · Yan zincir (sidechain) kompresörle dinamik reverb ducking kurulumu · erişim: 2026-11-25 · `teorik`
15. https://kevork-mastering.com/en/true-peak-levels · Ogg Vorbis kayıplı kodlama sonrası inter-sample True Peak taşması (+0.17 .. +1.02 dBTP) · erişim: 2026-11-25 · `teorik`
16. https://www.austinhaynesmusic.com/game-engine-loop-points · Oyun motoru loop noktaları, folded/wrap-around reverb kuyruğu ve çift-sesli geçiş · erişim: 2026-11-25 · `teorik`
17. https://docs.unity3d.com/2019.4/Documentation/ScriptReference/AudioSource.PlayScheduled.html · Unity `AudioSource.PlayScheduled` ve `AudioSettings.dspTime` ile sample-accurate müzik planlama · erişim: 2026-11-25 · `teorik`

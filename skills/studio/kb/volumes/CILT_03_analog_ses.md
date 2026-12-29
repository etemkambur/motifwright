# Cilt 3 — Analog Sentez, Bant Emülasyonu, Zarf Tasarımı ve Hibrit Ses Tasarımı

> **Faz:** 2 (Adım 2.1) · **Güncelleme:** 2026-11-25 · **Kapsam:** TAL-U-No-62 parametre haritası ve sentez reçeteleri, CHOWTapeModel fiziksel bant modellemesi (Jiles-Atherton histerezis, wow/flutter, hız/kayıp), rezonanslı filtre süpürmeleri ve kazanç telafisi, zarf/atak şekillendirme kontrastı, organik-sentetik hibrit tını, gerçek zamanlı tını dönüşümü (timbral morphing), gölge bas katmanlama ve mikro-doku katmanları.
> **Güvenilirlik ilkesi:** Her sayı `ölçüldü` (bu makinede REAPER 7.86 / `lab/*.json` ölçümü), `teorik` (akustik/DSP/literatür formülü) veya `sezgisel` (başlangıç aralığı) etiketi taşır.
> **Sıfır taklit:** Hiçbir sanatçı, grup, parça, yapımcı veya oyun adı içermez.

---

## 1. Analog Sentez Mimarisi ve TAL-U-No-62 Parametre Haritası

### 1.1 Sinyal Akışı ve Juno-Tipi DCO/VCF/Chorus Yapısı
Kurulu sanal analog sentezleyici `TAL-U-No-62` (`C:\Program Files\Common Files\VST3\TAL-U-No-62.dll`, VST2 x64, 50 parametre, `lab/vst3_params.json`, `ölçüldü`), klasik 1980'ler tek-DCO + alt-osilatör + 24 dB/okt rezonanslı alçak geçiren VCF + çift modlu BBD stereo chorus mimarisini modeller (`teorik`).

```text
DCO (SAW + PULSE/PWM + SUBOSC [-1 okt] + NOISE)
  -> Non-resonant HPF (HPCUTOFF)
  -> 24 dB/okt OTA VCF (CUTOFF, RESONANCE, FILTERCONTOUR, FILTERLFO, KEYFOLLOW)
  -> VCA (ADSR: AMPATTACK, AMPDECAY, AMPSUSTAIN, AMPRELEASE / ENVGATE)
  -> Stereo BBD Chorus (CHORUS1, CHORUS2)
```

- **DCO kararlılığı:** Sayısal kontrollü osilatör (DCO) perde kayması yapmaz; bu sayede akor içi faz vurması ve düşük oktav çamuru engellenir (`teorik`). Organik perde dalgalanması gerektiğinde ya `OSCLFOINTENSITY` çok düşük tutulur ya da zincir sonrasına `CHOWTapeModel` eklenir (Kural 4, `sezgisel`).
- **Eşzamanlı dalga karışımı:** Tek dalga seçmek yerine `SAW` (indeks 3), `SUBOSC`/`SUBOSCVOLUME` (indeks 4–5), `SQUAREPWINTENSITY` (indeks 9) ve `NOISEVOLUME` (indeks 6) aynı anda harmanlanabilir (`ölçüldü`, `lab/vst3_params.json`).
- **VCF öz-osilasyon:** `RESONANCE` (indeks 13) üst sınıra yaklaştığında 24 dB/okt filtre kesim frekansında saf sinüs üreten öz-osilasyona girer (`teorik`).
- **Chorus modları ve mono tuzağı:** `CHORUS1` (indeks 34) yavaş ve yumuşak stereo genişlik, `CHORUS2` (indeks 35) daha derin modülasyon verir; ikisinin birden açılması (I+II) yoğun fazlı 80'ler pad genişliği üretir (`teorik`). Ancak 140 Hz altı içerikte chorus kullanımı ciddi faz iptali yaratır; bu nedenle `HPCUTOFF` (indeks 11) açılmalı ve master'da Kural 38 (180 Hz Side HPF) çalışmalıdır (`ölçüldü`, Faz 0.10).

### 1.2 Doğrulanmış TAL-U-No-62 Parametre Referans Tablosu (`ölçüldü`)
Kaynak: `lab/vst3_params.json` (REAPER 7.86 `TrackFX_GetParamName` / `TrackFX_GetParam`, 2026-11-25, `ölçüldü`). Tüm değerler `[0.0, 1.0]` normalize aralığındadır.

| İndeks | Parametre Adı | Varsayılan | Görev ve Sentez Notu |
|---:|---|---:|---|
| 1 | `VOLUME` | 0.7504 | Çıkış kazancı (-18 dBFS RMS gain staging için 0.45–0.65 önerilir, `sezgisel`) |
| 3 | `SAW` | 1.0 | Testere dalgası anahtarı (tüm tam sayı harmonikler: `1/n`, `teorik`) |
| 4 / 5 | `SUBOSC` / `SUBOSCVOLUME` | 1.0 / 1.0 | 1 oktav alt kare dalga; sub katmanda ayrı sinüs kullanılacaksa `0.0` yap (Kural 19, `sezgisel`) |
| 6 | `NOISEVOLUME` | 0.0 | Beyaz gürültü; atak tıklaması veya hava dokusu için `0.03–0.12` (`sezgisel`) |
| 8 / 9 | `SQUAREPWMODE` / `SQUAREPWINTENSITY` | 0.0 / 0.0 | Darbe genişliği modülasyonu (PWM); LFO ile sıcak hareketli pad (`teorik`) |
| 11 | `HPCUTOFF` | 0.0 | Rezonanssız yüksek geçiren; pad ve lead'lerde bas temizliği için `0.25–0.45` (`sezgisel`) |
| 12 / 13 | `CUTOFF` / `RESONANCE` | 1.0 / 0.0 | 24 dB/okt LPF kesim ve Q rezonansı; Kural 5 & 18 ana otomasyon eksenleri (`ölçüldü`) |
| 15 / 17 | `FILTERCONTOUR` / `KEYFOLLOW` | 1.0 / 0.0 | Zarf→filtre derinliği ve klavye takibi (`0.5–0.8` üst notalarda doğal parlaklık, `sezgisel`) |
| 20–23 | `AMPATTACK / DECAY / SUSTAIN / RELEASE` | 0.0 / 0.6176 / 0.0 / 0.0 | Kural 35: keskin pluck `AMPATTACK=0.00–0.02`, kabaran pad `AMPATTACK=0.35–0.60` (`sezgisel`) |
| 24 / 25 | `LFO1RATE` / `LFO1DELAY` | 0.5441 / 0.0 | Yavaş PWM veya filtre nefesi (`0.15–0.35`, `sezgisel`) |
| 34 / 35 | `CHORUS1` / `CHORUS2` | 0.0 / 0.0 | Stereo genişlik; sub bas ve mono odaklı parçalarda `0.0/0.0` (`teorik`) |

### 1.3 Temel TAL-U-No-62 Başlangıç Reçeteleri (`sezgisel`)

| Reçete | DCO | HPF / VCF | ADSR | Chorus | Bağlı Kurallar |
|---|---|---|---|---|---|
| **Sıcak Kabaran Pad** | `SAW=1.0`, `PWM=0.45` (LFO), `SUB=0.0` | `HPF=0.35`, `CUTOFF=0.38`, `RES=0.12`, `KEYFOLLOW=0.55` | `A=0.48` (~250 ms), `D=0.60`, `S=0.80`, `R=0.55` | `CHORUS1=1.0`, `CHORUS2=0.0` | Kural 18, 35, 37 |
| **Keskin Analog Pluck / Çarpıştırma** | `SAW=1.0`, `NOISE=0.06`, `SUB=0.0` | `HPF=0.30`, `CUTOFF=0.22`, `RES=0.38`, `FILTERCONTOUR=0.75` | `A=0.00` (<3 ms), `D=0.28`, `S=0.10`, `R=0.18` | `0.0 / 0.0` (kuru ön plan) | Kural 21, 35 |
| **Doygun Orta Bas (Gölge Bas Üstü)** | `SAW=1.0`, `SUB=0.0` (sub ayrı izde) | `HPF=0.42` (~120 Hz), `CUTOFF=0.32`, `RES=0.18` | `A=0.02`, `D=0.45`, `S=0.65`, `R=0.20` | `0.0 / 0.0` (mono) | Kural 19, 36 |
| **Karanlık Filtre Süpürme Pedalı** | `SAW=1.0`, `PWM=0.30`, `SUB=0.0` | `HPF=0.30`, `CUTOFF: 0.12 -> 0.78`, `RES: 0.20 -> 0.58 -> 0.25` | `A=0.30`, `D=0.50`, `S=0.85`, `R=0.40` | `CHORUS1=1.0` | Kural 5, 18 |

**Ne zaman yanlış olur:** `CHORUS1+CHORUS2` açıkken `HPF=0.0` ve `SUBOSC=1.0` bırakmak; 140 Hz altında yoğun faz iptali oluşturur ve `mono_fold_loss_db < -1.5 dB` hatasına yol açar (`ölçüldü`).

---

## 2. Fiziksel Bant Modellemesi ve CHOWTapeModel (Kural 4 & 33)

### 2.1 Jiles-Atherton Histerezis Fiziği ve Parametre Haritası
`CHOWTapeModel` v2.11.4 (`C:\Program Files\Common Files\VST3\CHOWTapeModel.vst3`, 57 parametre, `lab/vst3_params.json`, `ölçüldü`), statik dalga şekillendiricilerden (waveshaper) farklı olarak ferromanyetik bant histerezisini **Jiles-Atherton diferansiyel denklemi** üzerinden gerçek zamanlı sayısal çözücülerle (RK2, RK4, NR4, NR8, STN) modeller (`teorik`, DAFx-19).

- **Sinyal hafızası:** Manyetizasyon $M$, yalnızca anlık manyetik alana $H$ değil bir önceki durumuna da bağlıdır ($\mathrm{d}M/\mathrm{d}H$); bu nedenle doygunluk seviyeye ve frekansa duyarlı organik harmonikler ve doğal tepe yuvarlaması (soft compression) üretir (`teorik`).
- **Üç kritik histerezis kontrolü (`ölçüldü` XML kimlikleri):**
  - `drive` (indeks 16, `[0.0, 1.0]`): Histerezis döngüsüne giren doğrusal olmayan kazanç.
  - `sat` (indeks 17, `[0.0, 1.0]`): Doyma eşiğinin sertliği (yükseldikçe harmonik yoğunluğu ve 3. harmonik artar).
  - `width` / Tape Bias (indeks 18, `[0.0, 1.0]`): Yüksek frekanslı AC ön-mıknatıslama akımı; `0.50` dengeli analog sıcaklık, `<0.30` ölü-bölge (under-biased) lo-fi kırçıl distorsiyon üretir (`teorik`).
- **Kritik Tuzak — `drywet` Ölçeği (Backlog B4, `ölçüldü`):** `CHOWTapeModel` XML durum bloğunda `drywet` parametresi `[0.0, 1.0]` değil **`[0.0, 100.0]` yüzde ölçeğindedir** (`lab/vst3_params.json` indeks 2). Kullanıcı şablonlarında `0.350` yazılması %35 değil **%0.35** (neredeyse tamamen kuru/etkisiz) demektir! %35 ıslak karışım için `35.0`, paralel return izi için `100.0` yazılmalıdır (`ölçüldü`).
- **Kayıp ve bant hızı (`speed`, indeks 26):** 15 ips (`15.0`) stüdyo şeffaflığı ve hafif üst yumuşatma, 7.5 ips (`7.5`) daha belirgin üst frekans düşüşü ve kafa boşluğu (playhead gap) rezonansı verir (`teorik`).
- **Oversampling (`os_factor`, indeks 20/22):** Doygunluk doğrusal olmayan harmonikler ürettiği için aliasing'i engellemek adına en az 2x–4x oversampling (ve `os_render_like_realtime=1.0`) kullanılır (`teorik`).

### 2.2 Wow ve Flutter Perde Modülasyonu Matematiği (Kural 4)
Bant taşıma mekanizmasındaki capstan ve makara hız sapmaları zamanla değişen gecikme hattı üzerinden perde modülasyonu oluşturur (`teorik`, DAFx-19):

$$\Delta f_{\text{cent}}(t) = 1200 \cdot \log_2\!\left(1 + \frac{\Delta v(t)}{v_0}\right) \approx 1731.23 \cdot \frac{\Delta v(t)}{v_0}$$

- **Frekans ayrımı (`teorik`):**
  - **Wow:** `0.4–1.2 Hz` (literatürde genel alt sınır `0.5–6 Hz`; AES ağırlıklandırma en hassas bölgeyi `~4 Hz` civarında tanımlar). Yavaş ve müzikle nefes alan perde salınımı verir (`teorik`).
  - **Flutter:** `6–14 Hz` (genel üst bölge `>6 Hz`). Hızlı modülasyon; yüksek derinlikte pürüzlü/sulu tını bozulmasına döner (`teorik`).
- **Psikoakustik eşik (`teorik`):** İzole karmaşık tonlarda eğitimli kulaklar `5–6 cent` sapmayı (sürekli tonda `%0.14–0.2% RMS` hız sapması ≈ `±2.4–3.5 cent`) fark eder; `±10 cent` sınırı içinde kalan yavaş modülasyon "bozuk akort" yerine "analog sıcaklık" olarak algılanır (`teorik`; Kural 4 hedef aralığı `±7…±9 cent` / kabul testi `≤ ±10 cent`, `ölçüldü` reçete: `recipes/rule_04.py`).
- **Kapsam sınırı (Kural 4 ↔ Kural 19):** `100 Hz` altı sub-bas katmanında wow/flutter ve ±cent detune **kesinlikle yasaktır**; yavaş faz kayması sub ile orta bas arasında periyodik genlik düşüşü (faz vurması / beating) oluşturur (`teorik`).

---

## 3. Rezonanslı Low-Pass Filtre Süpürmeleri ve Kazanç Telafisi (Kural 5)

### 3.1 Eksponansiyel Kesim Eğrisi ve Q Kazanç Matematiği
İnsan kulağı frekansı doğrusal değil **logaritmik (oktav bazlı)** algılar; bu nedenle `16–32 ölçü` süren bir gerilim süpürmesinde kesim frekansı $f_c(u)$ ($u \in [0, 1]$) eksponansiyel eğriyle açılmalıdır (`teorik`):

$$f_c(u) = f_{\text{start}} \cdot \left(\frac{f_{\text{end}}}{f_{\text{start}}}\right)^u$$

Doğrusal bir süpürme (ör. 200 Hz → 8000 Hz) toplam sürenin ilk %5'inde 200→600 Hz (1.58 oktav) geçerken, son %50'sinde yalnızca 4000→8000 Hz (1 oktav) ilerler ve gerilim eğrisi dengesizleşir (`teorik`).

- **Rezonans (Q) tepe şişmesi:** 2. derece rezonanslı alçak geçiren biquad filtrede $Q > 1/\sqrt{2} \approx 0.707$ iken kesim frekansı civarında genlik zirvesi yaklaşık $|H(f_r)| \approx Q$ katsayısıyla büyür:
  $$\Delta L_{\text{peak}}(\text{dB}) \approx 20 \log_{10}(Q) \quad (Q \gg 0.707, \text{ teorik})$$
  Örneğin $Q = 3.0$ iken kesim frekansında **+9.5 dB** dar bant rezonans tepe enerjisi oluşur; bu durum hem kısa dönem ses yüksekliğini (short-term LUFS) hem de True Peak değerini ani biçimde fırlatır (`teorik`).
- **Zorunlu eşzamanlı kazanç telafisi (`RULES/CONFLICTS.md` Sıra Kuralı #2):** Q yükselirken genlik telafisi aynı otomasyon döngüsünde ters orantılı uygulanır (`G_comp ≈ -1.5 … -4.5 dB` / dinamik tepe kontrolü), ve süpürmenin tepe noktasında (son %15'lik dilim) Q kademeli olarak geri çekilir (`Q_peak → 0.8–1.0`) ki dorukta ince ıslık değil geniş dolgun spektrum kalsın (`ölçüldü`, `recipes/rule_05.py`).
- **Kural 5 ↔ Kural 33 etkileşimi:** Rezonanslı filtre çıkışı yüksek seviyede paralel bant doygunluğuna (`Parallel Tape`) girerse doygunluk rezonans tepesini daha da şişirir; süpürme sırasında paralel send `−6 dB` düşürülür (`sezgisel`, `RULES/CONFLICTS.md`).

**Ne zaman yanlış olur:**
- Sub-bas (<100 Hz) filtrenin içinden geçiyorsa: rezonans tepesi 60–90 Hz'ten geçerken True Peak +4…+8 dB taşar (`teorik`).
- Süpürme bir oyun loop'unun dikişinden kesilerek geçiyorsa: başlangıç ve bitiş spektrumu uyumsuzlaşır (Kural 5 `loop_modu: dikkat` — loop içinde yalnızca kapalı simetrik kemer `aç→kapa` olarak kullanılabilir).

---

## 4. Zarf / Atak Şekillendirme Kontrastı (Kural 35)

### 4.1 Zaman Alanında Ayrıştırma (Maskelemeyi Önleme)
Aynı frekans bandında çalan iki enstrüman **atak süresi (attack time / log attack time)** açısından iki ayrı kümeye ayrıldığında, insan işitme sistemi onları tek bir bulanık kütle yerine iki ayrı işitsel akış (auditory stream) olarak çözer (`teorik`, Bregman işitsel sahne analizi).

| Küme | Atak Süresi | Tipik Kaynaklar (Faz 0 Lab `ölçüldü` + Sentez `sezgisel`) | Müzikal Görev |
|---|---|---|---|
| **Keskin Atak (Transient)** | `0–5 ms` (`ölçüldü`: SSO Grand Piano `1.45 ms`, SSO Marimba `1.46 ms`, VSCO Violin Pizz `2.04 ms`) | Piyano, marimba, pizzicato, keskin analog pluck (`AMPATTACK ≤ 0.02`), perküsyon | Ritmik netlik, zaman ızgarası, ön plan artikülasyonu |
| **Kabaran Yavaş Atak (Swell)** | `150–400 ms` (`ölçüldü`: VPO3 Violin Sec Sustain `127.96 ms`, VPO3 PERF düşük CC1 `178–1000 ms`) | Analog pad (`AMPATTACK=0.38–0.58`), yaylı şişme (CC1 swell), ters geçişler | Armonik yatak, duygusal hacim, arka plan sıcaklığı |

- **Önceden tetikleme (Pre-delay / Negative Track Delay):** `150–400 ms` atak süresine sahip bir pad tam vuruşta tetiklenirse, algılanan doruk noktası 1/8–1/4 nota geç kalır ve ritmik ızgarayı sürükler (`teorik`). Çözüm: ya MIDI notası `80–150 ms` erken tetiklenir ya da akor değişimleri 1 vuruş önceden kabarmaya başlar (`sezgisel`, reçete: `recipes/rule_35.py`).
- **Zarf eğrisi biçimi:** Doğrusal (linear) yükselme mekanik duyulur; eksponansiyel veya S-eğrisi (raised-cosine) yükselme nefesli/yaylı fiziğine daha yakındır (`teorik`).

---

## 5. Hibrit Tını, Spektral El Değiştirme ve Mikro-Doku

### 5.1 Organik–Sentetik Doku Çarpıştırma (Kural 21)
Doğal akustik bir vurmalı/çekmeli katman (pizzicato yaylı veya marimba: kısa sönüm, zengin organik geçici tepe, `1.5–18 ms` atak, `ölçüldü`) ile keskin filtreli sentetik bir katman (TAL-U-No-62 testere + 24 dB/okt rezonanslı VCF) aynı anda fakat **ayrık kayıt/spektral şeritlerde** birleştirilir (`teorik`, `recipes/rule_21.py`).
- **Kapsam kilidi (`RULES/CONFLICTS.md`):** Kural 21'in parlak sentetik üst harmonikleri `Synth/Pad` veya `FX/EarCandy` bus'ına yazılır; `Piano Bus`'ın `hf_above_4k_pct ≤ %0.05` (keçe/sıcak piyano) hedefi hiçbir zaman bu kuralla kirletilmez (`ölçüldü`).

### 5.2 Gerçek Zamanlı Tını Dönüşümü — Timbral Morphing (Kural 18)
Sabit bir nota veya tekrarlanan ostinato üzerinde, armoni/melodi değişmeden yalnızca **spektral zarf (spectral centroid)** ve **katman karışımı** `8–32 ölçü` boyunca sürekli dönüştürülür (`teorik`, Caetano & Rodet / IRCAM):
- **Eşit-güçlü crossfade (Equal-Power):** İki seviye-eşleştirilmiş kaynak (ör. keçe piyano / organik yaylı → analog pad / filtreli synth) arasındaki geçişte doğrusal çapraz geçiş orta noktada **−3.01 dB** enerji çukuru yaratır (`teorik`). Bunun yerine kosinüs/sinüs eşit-güçlü eğri kullanılır:
  $$w_A(u) = \cos\!\left(\frac{\pi}{2} u\right), \quad w_B(u) = \sin\!\left(\frac{\pi}{2} u\right), \quad w_A^2 + w_B^2 = 1 \quad (\text{teorik})$$
- Eşzamanlı olarak kaynak A'da LPF kapanırken kaynak B'de LPF açılır; böylece STFT spektral ağırlık merkezi (spectral centroid) basamak/sıçrama olmadan monoton kayar (`ölçüldü`, `recipes/rule_18.py`).

### 5.3 Gölge Bas Katmanlama (Kural 19)
Tek bir enstrümanla hem sub derinliği hem de orta-bas karakteri üretmek çoğu zaman çamurlaşma veya faz bozulması yaratır (`teorik`). Kural 19 bası iki fiziksel şeride ayırır (`recipes/rule_19.py`):
1. **Sub Katmanı (`45–75 Hz`, `Sub Bass` izi):** Saf sinüs (veya 80 Hz 24 dB/okt LPF'li temiz temel), **%100 mono**, sıfır chorus, sıfır detune (`low140_side_to_mid_db ≤ -20 dB`, `ölçüldü`).
2. **Orta Bas Katmanı (`120–250 Hz`, `Mid Bass` izi):** `100–110 Hz` 24 dB/okt HPF ile alt ucu kesilmiş, hafif doygun testere/üçgen veya kontrbas+bant katmanı; bu şerit temel sub ile frekans bandı paylaşmadığı için **faz iptali matematiksel olarak engellenir** (`teorik`, crossover izolasyonu).

### 5.4 Spektral El Değiştirme (Kural 34)
Piyano ve yaylı topluluğu gibi geniş aralıklı iki aile `2–4 ölçü` içinde oktav/bant takası yapar: A bölümünde piyano üst kayıtta (`500–2500 Hz`) ve yaylı alt-orta kayıtta (`150–500 Hz`) iken, B bölümünde yaylı üst kayda yükselir ve piyano sıcak orta-alt kayda iner (`teorik`, `recipes/rule_34.py`). Toplam miks spektral dengesi sabit kalırken dinleyici canlı bir tını rölesi duyar; Kural 10 (tek enstrüman oktav kaydırma) ile aynı bölümde kullanılmaz (`RULES/CONFLICTS.md`).

### 5.5 Mikro-Doku ve Hayalet Katmanlar (Kural 13)
Ana miksin **`-24 dB` altında** (`≤ -22 dB`, `sezgisel`/`ölçüldü`), `140 Hz` (tercihen `400 Hz`) üstünde geniş stereo alana yayılan düşük seviyeli doku katmanıdır (ince yüksek harmoni fısıltısı, yumuşak mekanik/hava dokusu veya uzak arpej hayaleti; `recipes/rule_13.py`).
- **Psikolojik etki:** Bilinçli odakta fark edilmez ama kapatıldığında uzamın "boşaldığı" hissedilir (`teorik`). Mono toplamada çökme yaratmaması için ters fazlı (`corr < 0`) stereo hileler yasaktır; hafif L/R zamansal/spektral dekorrelasyon ile `mono_fold_loss_db ≥ -1.5 dB` korunur (`ölçüldü`).

---

## 6. Gerçek Müzikte Gözlem (Faz 1 & Faz 2 Kulak Paketleri)

- **Baseline spektral imza (`lab/baseline.json`, `ölçüldü`):** Yazarın 11 Reaper parçasında medyan enerji dağılımı alt-orta (`low_60-250`: `%38–%45`) ve orta-alt (`lowmid_250-1k`: `%45–%59`) bölgelerinde yoğunlaşırken, `hf_above_4k_pct` yalnızca `%0.002–%0.041` aralığındadır (`air_>10k = %0.0`). Bu durum sıcak, analog-yumuşak, parlaklığı kontrollü bir ses tasarım estetiğine işaret eder (`ölçüldü`).
- **Alt-üst kontrastı (`lab/ears_phase1.md`, `ölçüldü`):** `t03` (`sub_<60 = %15.39`) ve `t10` (`sub_<60 = %9.38`) derin sub tabanı üzerinde ince üst katmanlarla Kural 3 + Kural 19 mimarisini sergiler; buna karşılık `t02` (`sub_<60 = %0.018`) kasıtlı sub-sız orta-kayıt dokusu sunar.
- **Faz 2 reçete gözlemleri:** Kural 4, 5, 13, 18, 19, 21, 34 ve 35'in ÖNCE/SONRA spektrogram ve metrik karşılaştırmaları `lab/ears_phase2.md` dosyasında kayıtlıdır (`ölçüldü`).

---

## 7. Kaynakça (12 Benzersiz Doğrulanmış Kaynak)

1. https://tal-software.com/products/tal-u-no-62 · TAL-U-No-62 sanal analog sentezleyici mimarisi (DCO, 24 dB/okt öz-osilasyonlu VCF, HPF, chorus) · erişim: 2026-11-25 · `teorik`
2. https://www.roland.com/global/products/rc_juno-60 · Juno-60 tek DCO, sub-osilatör, VCF ve Chorus I / II / I+II mimarisi · erişim: 2026-11-25 · `teorik`
3. https://chowdsp.com/manuals/ChowTapeManual.pdf · CHOWTapeModel resmi kullanım kılavuzu: Jiles-Atherton histerezis çözücüleri (RK2/RK4/NR4/NR8/STN), Drive, Saturation, Bias · erişim: 2026-11-25 · `teorik`
4. https://www.dafx.de/paper-archive/2019/DAFx2019_paper_3.pdf · Chowdhury (DAFx-19), "Real-time Physical Modelling for Analog Tape Machines": manyetik histerezis denklemi ve modüle gecikme hattıyla wow/flutter · erişim: 2026-11-25 · `teorik`
5. https://github.com/jatinchowdhury18/AnalogTapeModel/wiki/User-Manual · CHOWTapeModel wow, flutter, degrade ve chew parametre tanımları · erişim: 2026-11-25 · `teorik`
6. https://pspatialaudio.com/wow.htm · Wow ve flutter işitsel algı eşikleri (DLF, FMDL, NHK 0.14% RMS eşiği) · erişim: 2026-11-25 · `teorik`
7. https://www.voicescience.org/lexicon/pitch · Perde fark eşiği (JND: karmaşık tonlarda 5–6 cent, logaritmik cent ölçeği) · erişim: 2026-11-25 · `teorik`
8. https://www.soundonsound.com/techniques/responses-resonance · Rezonanslı alçak geçiren filtre Q davranışı, kesim tepesi ve öz-osilasyon · erişim: 2026-11-25 · `teorik`
9. https://www.fabfilter.com/learn/synthesis-and-sound-design/basics-filters · Sentez filtre tipleri, rezonans tepe etkisi ve filtre süpürmesi · erişim: 2026-11-25 · `teorik`
10. http://articles.ircam.fr/textes/Caetano13a/index.pdf · Caetano & Rodet (IRCAM): spektral ve zamansal zarf rehberli müzikal tını dönüşümü (timbral morphing) · erişim: 2026-11-25 · `teorik`
11. https://timbreandorchestration.org/writings/timbre-lingo/spectral-envelope · Spektral zarf, spectral centroid ve enstrüman tını ayrımı · erişim: 2026-11-25 · `teorik`
12. https://3dphaseshift.com/layering-phase-cancellation-mud.html · Sub-bas (<90 Hz) tek sahip kuralı, 24 dB/okt crossover ile faz iptalini önleme · erişim: 2026-11-25 · `teorik`
13. https://www.masteringbox.com/learn/what-are-transients-in-audio · Geçici (transient) atak süresi, doğrusal vs eksponansiyel zarf şekillendirme · erişim: 2026-11-25 · `teorik`

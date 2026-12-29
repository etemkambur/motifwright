# CİLT 7 — Melodi ve Form

> **Faz:** 1 · **Bağımlılık:** Faz 0 (`tools/midiio.py`, `tools/lint_midi.py`, `tools/intent_to_midi.py`)
> **Sıfır taklit:** Tüm ilkeler soyut müzik teorisi, müzik bilişi ve hesaplamalı müzikoloji ölçütlerine indirgenmiştir. Her sayısal değer güvenilirlik etiketi taşır (`ölçüldü`, `teorik`, `sezgisel`).
> **Eşlik eden kod:** `tools/melody_metrics.py` · **İlgili kurallar:** Kural 10, 14, 15, 16, 22, 26, 27, 28, 40.

---

## 1. Melodi Konturu ve Bilişsel Mimarisi

Bir melodi, tek tek mutlak perdelerden önce **yön değişim eğrisi (kontur)** olarak belleğe kaydedilir. Dinleyici çoğu kez tam yarım ses aralıklarını anımsamadan önce cümlenin "yükselip zirveye çıktığını ve yumuşakça indiğini" hatırlar (`teorik`).

### 1.1 Kemer (Arch) Kontur ve Huron 9 Sınıfı
Büyük halk müziği ve tonal korpus çalışmalarında (Essen koleksiyonu, 6.251 melodi; MeloSol korpusu) cümlelerin belirgin biçimde **dışbükey kemer (convex arch)** eğrisi izlediği gösterilmiştir (`teorik` — bkz. Kaynakça: Huron 1996, Empirical Musicology Review). Standart uzunluktaki cümlelerde kemer kontur oranı yaklaşık **%40** civarındadır ve rastgele dağılımın çok üzerindedir (`teorik`).

Hesaplamalı kontur sınıflamasında bir cümlenin ilk notası ($p_{\text{ilk}}$), ara notalarının ortalaması ($\bar{p}_{\text{orta}}$) ve son notası ($p_{\text{son}}$) karşılaştırılarak **9 küresel kontur sınıfı** elde edilir (`teorik` — `tools/melody_metrics.py:classify_huron_contour`):
- `convex_arch` (↑ sonra ↓): En yüksek bellek tutunumu; enerji çıkışı + çözülme inişi.
- `concave_inverted_arch` (↓ sonra ↑): Sorgulayıcı, askıda kalan açılış veya köprü (bridge) cümleleri.
- `ascending` (↑↑): Gerilim tırmanışı, ön-doruk yükselişi.
- `descending` (↓↓): Çözülme, teslimiyet, outro/soyulma cümleleri (Kural 22 ile doğal uyum).
- `horizontal` (==): Ostinato, resitatif veya ritmik vurgu odaklı statik çizgiler (bölüm içi kontrast için kullanışlı, ancak tüm parçaya yayılırsa `FAILURE_MODES #12`).
- Hibrit 4 sınıf: `ascending_horizontal`, `horizontal_ascending`, `descending_horizontal`, `horizontal_descending`.

### 1.2 Zirve (Climax) Yerleşimi
- Etkili bir melodik cümlede veya bölümde **tekil ve açık bir perde zirvesi** bulunur; aynı en yüksek notaya art arda 4–5 kez çarpmak gerilim hiyerarşisini düzleştirir (`teorik`).
- Zirve konumu genellikle cümlenin veya formun **%55–%75** aralığında (altın oran civarı, `0.55–0.75` normalize konum) oturur (`sezgisel` / korpus eğilimi `teorik`).
- Çıkış aşamasında aralık sıçramaları (4'lü, 5'li, 6'lı) daha sık görülürken, iniş aşaması ağırlıklı olarak yanaşık adımlarla (2'li) çözülür (`teorik` — Chiu & Temperley; UC Merced korpus analizi).

**Ne zaman yanlış olur:**
- Tüm cümlelerin aynı 3–4 yarım ses aralığında dönüp durması (`range_semitones < 5`, `FAILURE_MODES #12`).
- Zirve notasına 1. ölçüde çıkıp kalan 7 ölçüde sürekli aynı tepeyi tekrarlamak: dinleyicide hedefe ulaşma duygusu erken tükenir.

---

## 2. Aralık Dağılımı, Adım Ataleti ve Sıçrama Telafisi

### 2.1 Yanaşık Adım Baskınlığı (Pitch Proximity)
İnsan işitsel akış ayrıştırması (auditory streaming) ve ses üretimi enerji ekonomisi nedeniyle melodik hareketlerin çoğunluğu **küçük aralıklarla** gerçekleşir (`teorik` — Huron 2001/2006; Chiu & Temperley 2024):
- **Tekrar (0 yarım ses / unison):** Ritim ve vurgu üretir; aşırıya kaçarsa (`> %50`) çizgi donuklaşır (`sezgisel` eşik, `melody_metrics.py:EXCESS_REPEATED_PITCH`).
- **Yanaşık adım (1–2 yarım ses, m2/M2):** Doğal melodik omurga. Akıcı, söylenebilir melodilerde toplam hareketin **%55–%75**'ini oluşturur (`sezgisel` hedef; korpuslarda dominant küme `teorik`).
- **Küçük atlama (3–4 yarım ses, m3/M3):** Akor rengi ve karakter taşır; hedef oran **%15–%25** (`sezgisel`).
- **Sıçrama (≥ 5 yarım ses, P4 ve üstü):** Dramatik vurgu, soru işareti veya enerji kırılması yaratır; hedef oran **%5–%20** (`sezgisel`). **%45 üzeri** sıçrama oranı işitsel akışın iki ayrı sese bölünme riskini (stream segregation) doğurur (`teorik` / `melody_metrics.py:DISJUNCT_LINE`).
- **Oktav üstü sıçrama (> 12 yarım ses):** `tools/lint_midi.py:check_leaps` tarafından **%10** üzerinde uyarılır (`teorik` eşik).

### 2.2 Sıçrama Sonrası Ters Dönüş (Post-Skip Reversal / Gap-Fill)
Eugene Narmour'un **İma–Gerçekleşme (Implication–Realization, I-R)** modeli ve David Huron'un **Regresyon / Post-Skip Reversal** bulgularına göre (`teorik`):
- Küçük bir aralık (1–4 yarım ses) aynı yönde devam etme beklentisi (*step inertia* / kayıt yönü sürekliliği) yaratır.
- Büyük bir sıçrama (**≥ 5 yarım ses**, örn. yükselen 5'li `+7` veya 6'lı `+8/+9`) sonrasında dinleyici zıt yönde yanaşık bir adım (`-1` veya `-2`) ile açılan boşluğun doldurulmasını (**gap-fill**) bekler (`teorik`).
- Ölçüt (`melody_metrics.py:post_skip_reversal_ratio`): Sıçramaların **≥ %60–%75**'inin zıt yönde telafi edilmesi çizgiyi organik kılar (`sezgisel` tasarım hedefi). Zıt dönüşün bilinçli olarak *yapılmaması* (iki aynı yönlü sıçrama art arda) yüksek sürpriz / çığlık etkisi üretir; yalnızca doruk veya kırılma anlarında saklanır.

**İlgili kurallar:** Kural 10 (Oktav/Tessitura Kaydırma — aynı motifin farklı yükseklikte enerji değiştirmesi), Kural 28 (Ters Yönlü Melodik Hareket — iki sesin aralık bağımsızlığı).

---

## 3. Cümle Yapıları ve Asimetrik Gruplamalar

Klasik ve çağdaş form teorisinde (*Open Music Theory*, Caplin biçimsel işlevler teorisi) melodik düşünceler temel birimlerden (**motif** → **temel fikir / basic idea**) cümle tiplerine örülür (`teorik`):

### 3.1 Periyot (Period — 4+4 Soru-Cevap)
Toplam **8 ölçü** (iki 4 ölçülük cümle) ve **iki ayrı kadans** ile tanımlanır (`teorik`):
1. **Öncül (Antecedent, 1–4. ölçüler):** 2 ölçülük Temel Fikir (BI) + 2 ölçülük Karşıt Fikir (CI) → **zayıf kadans** (Yarım Kadans `V` veya Eksik Otantik Kadans `IAC`). "Soru" hissi bırakır.
2. **Ardıl (Consequent, 5–8. ölçüler):** Aynı Temel Fikrin tekrarı/varyasyonu (`BI'`) + güçlendirilmiş Karşıt Fikir → **güçlü kadans** (Tam Otantik Kadans `PAC`, ya da karanlık/döngüsel stillerde modal veya Kural 25 asılı kapanış). "Cevap" hissi verir.

### 3.2 Tümce (Sentence — 2+2+4 İvme)
Tek bir **8 ölçülük** birleşik cümledir ve sonunda **tek kadans** taşır (`teorik`):
1. **Sunum (Presentation, 1–4. ölçüler):** 2 ölçülük Temel Fikir (`BI`) + hemen ardından tekrar veya sekans (`BI'`). Kadans yoktur; fikir belleğe çakılır.
2. **Devam (Continuation, 5–8. ölçüler):** Motifin küçültülmesi (**fragmentation**, 2 ölçü → 1 ölçü → 1/2 ölçü), armonik ritmin hızlanması ve doğrudan kadansa sürüş.

### 3.3 Asimetrik ve Eklemeli Gruplamalar (3+3+2, 5+3, 7 Ölçü)
`FAILURE_MODES #8` (her şeyin 8/16 ölçü katında değişmesi) tuzağını kırmak için mikro ve makro düzeyde **asimetrik gruplama** kullanılır (`teorik` — Open Music Theory *Rhythm and Meter*; Pressing eklemeli ritim modeli):
- **Tresillo (3+3+2):** 8 vuruşluk/sekizlik/onaltılık bir birimin bölünmeli `2+2+2+2` yerine eklemeli `3+3+2` (noktalı dörtlük + noktalı dörtlük + dörtlük veya `3+3+2` onaltılık) olarak gruplanmasıdır (`teorik`). Vurgu noktaları indeks `{0, 3, 6}` üzerindedir ve `4/4` zemininde "sahte üçleme" gerilimi ile ileri itki üretir.
- **Çift Tresillo (3+3+3+3+2+2):** 16 birimlik döngüde vuruş başlangıçları `{0, 3, 6, 9, 12, 14}` (veya `{0, 3, 6, 8, 11, 14}` periyodik ikiye katlama) ile 2 ölçülük gerilim yayı oluşturur (`teorik`).
- **Makro Asimetrik Cümleler:** 7 ölçülük (4+3), 9 ölçülük (4+5) veya 10 ölçülük (4+4+2 uzatma/elision) cümleler, özellikle `CONSTRAINTS.md` #7 ("hiçbir bölüm 8'in katı olmaz") devredeyken aranje klişesini doğrudan kırar (`sezgisel`).
- **Soru–Cevap Paslaşması (Call & Response):** Öncül 1. enstrümanda (örn. solo keman/flüt), ardıl 2. enstrümanda (örn. klarnet/piyano) verilir; bu yapı **Kural 9**'un doğrudan melodik iskeletidir.

**Ne zaman yanlış olur:**
- Nefessiz sürekli nota akışı (`rest_ratio < %3`, `melody_metrics.py:NO_BREATHING_SPACE`): cümle sınırları silinir, melodi arpej dokusuna dönüşür. İyi bir melodide toplam sürenin en az **%10–%25**'i cümle arası nefes ve eslerden oluşur (`sezgisel`).

---

## 4. Tekrar / Varyasyon Oranı ve Beklenti–Sürpriz (ITPRA)

### 4.1 Bellek Ekonomisi: Ne Kadar Tekrar?
Dinleyici belleği **tanıdıklık (düşük entropi)** ile **yenilik (yüksek entropi)** arasındaki optimum noktada ("inverted-U" / Wundt eğrisi) en yüksek ödülü alır (`teorik`).
- **Aşırı tekrar (`interval_3gram_repetition > 0.85`):** Mekanik loop hissi, dinleyici yorgunluğu.
- **Sıfır tekrar (`interval_3gram_repetition == 0.0`):** Sürekli yeni malzeme; akılda kalıcı kanca (hook) oluşmaz, "savrulan melodi".
- **Hedef çalışma bandı (ölçülebilir):**
  - 3-aralıklı n-gram tekrar oranı: **0.25 – 0.65** (`sezgisel` başlangıç hedefi; kulak paketi ve parça testleriyle kalibre edilir).
  - Ritim 3-gram tekrar oranı: **0.35 – 0.75** (`sezgisel` — ritmik iskelet perdeden daha sabit tutulduğunda dinleyici armoni/perde değişimlerini kolayca takip eder; Kural 20 ile birebir örtüşür).
  - "Üç kuralı" (A – A – B veya A – A' – B): Bir fikir ilk duyulduğunda yenidir, ikincide kural/beklenti kurulur, üçüncüde kırılma (sürpriz) maksimum duygusal etkiyi verir (`teorik` — beklenti psikolojisi).

### 4.2 ITPRA Beklenti–Sürpriz Döngüsü (Huron, 2006)
David Huron'un **ITPRA** kuramı, müzikal beklentinin 5 ardışık psikolojik tepkisini tanımlar (`teorik` — bkz. Kaynakça: Leonardo Reviews; MUTOR Unit 10):
1. **I — Imagination (İmgelem):** Olay gerçekleşmeden çok önce olası gelişimi zihinde canlandırma (form beklentisi).
2. **T — Tension (Gerilim):** Beklenen olayın hemen öncesinde fizyolojik uyarılma (örn. Kural 2 Ön-Patlama Vakumu veya V7/sus4 akorunun asılı kalması).
3. **P — Prediction (Tahmin):** Olay anında tahminin tutmasıyla üretilen mikro-ödül (doğru çözülen kadans, geri dönen ana motif).
4. **R — Reaction (Tepki):** Beklentinin sert kırıldığı anda oluşan refleksif irkilme/şaşırma (Kural 24 kromatik medyant, Kural 29 tek ölçülük metrik kırılma, Kural 15 sahte giriş).
5. **A — Appraisal (Değerlendirme):** Refleksif tepkiden hemen sonra gelen bilinçli anlamlandırma ("beklenmedikti ama bütünün içinde anlamlı"). **Kontrast değerlemesi (contrastive valence):** Gerilim ve kısa süreli sürpriz ne kadar net kurulursa, ardından gelen çözümün hazzı o denli yükselir (`teorik`).

---

## 5. Ölçülebilir Melodi Metrikleri (`tools/melody_metrics.py`)

Cilt 7 ilkeleri kod olarak `tools/melody_metrics.py` içinde gerçeklenmiştir (bağımlılıksız, yalnızca `midiio.py` kullanır). Her MIDI üretimi sonrasında çalıştırılabilir:

```powershell
python tools/melody_metrics.py <dosya.mid> --track Piano --json renders/<id>/melody_metrics.json
```

| Metrik | Tanım / Formül | Referans Aralık | Güvenilirlik | Hata Bayrağı |
|---|---|---|---|---|
| `contour.huron_class` | Başlangıç / orta ortalama / bitiş 9-sınıf kontur | Bölüm işleviyle uyumlu (`convex_arch` ana temalarda güçlü) | `teorik` | — |
| `range_semitones` | $\max(p) - \min(p)$ (yarım ses) | 7–17 y.s. (tek cümle 5–12, tam parça 10–19) | `sezgisel` | `< 5` → `FLAT_CONTOUR` |
| `intervals.stepwise_ratio` | $1 \le |\Delta p| \le 2$ oranı | 0.50–0.75 | `sezgisel` | — |
| `intervals.leap_ratio` | $|\Delta p| \ge 5$ oranı | 0.05–0.25 | `sezgisel` | `> 0.45` → `DISJUNCT_LINE` |
| `intervals.unison_ratio` | $\Delta p = 0$ oranı (jSymbolic M9) | 0.05–0.30 | `teorik` / `sezgisel` | `> 0.50` → `EXCESS_REPEATED_PITCH` |
| `intervals.post_skip_reversal_ratio` | $|\Delta p_i| \ge 5$ sonrası $\text{sgn}(\Delta p_{i+1}) = -\text{sgn}(\Delta p_i)$ oranı | ≥ 0.60 | `teorik` / `sezgisel` | — |
| `intervals.interval_entropy_bits` | $H = -\sum_k P(\Delta p_k)\log_2 P(\Delta p_k)$ | 1.5–3.2 bit (monoton = 0) | `teorik` / `sezgisel` | — |
| `contour.contour_entropy_bits` | $\{U, D, S\}$ Shannon entropisi (maks. $\log_2 3 \approx 1.585$) | 0.90–1.50 bit | `teorik` | — |
| `repetition.interval_3gram_repetition` | $1 - \frac{|\text{benzersiz 3-gram}|}{\text{toplam 3-gram}}$ | 0.25–0.65 | `sezgisel` | `0.0` veya `> 0.85` |
| `phrases.rest_ratio` | Toplam zaman içindeki es/sessizlik oranı | 0.08–0.30 | `sezgisel` | `< 0.03` → `NO_BREATHING_SPACE` |
| `contour.climax_pos_ratio` | İlk en yüksek nota konumu $[0, 1]$ | 0.50–0.80 | `sezgisel` | — |

---

## 6. Form Şablonları (Lineer 2.5–4.5 dk ve Oyun Loop)

### 6.1 Lineer Form Şablonları (Albüm / Sinematik, 150–270 sn)
90–100 BPM ve `4/4` ölçüde 1 ölçü ≈ 2.4–2.67 sn'dir; dolayısıyla **2.5–4.5 dakika ≈ 56–112 ölçü** aralığına karşılık gelir (`teorik`: $N_{\text{ölçü}} = \frac{T_{\text{sn}} \cdot \text{BPM}}{60 \cdot 4}$). `director.py` gerilim eğrisinde $\max(\text{gerilim}) - \min(\text{gerilim}) \ge 5$ kuralını zorunlu kılar (`ölçüldü`, `tools/director.py`).

1. **Çok Perdeli Dramatik Ark (Kural 14 uyumlu — ~80–96 ölçü, 3.2–4.0 dk):**
   - `Giriş (8–12 ölçü, gerilim 1–2)` → `A Sergileme (16 ölçü, gerilim 3–4)` → `B Gelişme/Kırılma (14–16 ölçü, gerilim 6–7)` → `Ön-Doruk Vakumu (Kural 2, 1–2 ölçü, gerilim 2)` → `C Doruk (16 ölçü, gerilim 9–10)` → `D Soyulma / Kapanış (12–16 ölçü, Kural 22 veya 40, gerilim 4→1)`.
2. **Sahte Giriş + Yükselen Spiral (Kural 15 uyumlu — ~64–84 ölçü, 2.6–3.5 dk):**
   - `Sahte Açılış (6–8 ölçü, lo-fi/tek enstrüman, gerilim 2)` → `Kırılma & A (14 ölçü, gerilim 5)` → `A' Genişleme (14 ölçü, gerilim 7)` → `Köprü / Yarı-Hız (Kural 8, 10 ölçü, gerilim 6)` → `C Doruk (14 ölçü, gerilim 9)` → `Coda (8–10 ölçü, gerilim 2)`.
3. **Asimetrik Sinematik Yay (Kısıtlama #7 uyumlu — 71 ölçü, ~3.0 dk @ 95 BPM):**
   - `7 + 12 + 10 + 14 + 9 + 12 + 7` ölçülük bölümler; 8'in katı hiç kullanılmadan akıcı beklenti kayması.

### 6.2 Oyun Müziği Loop ve Adaptif Form Şablonları
Oyun müziğinde oyuncunun bir sahnede 20 saniye mi 15 dakika mı kalacağı belirsizdir (`teorik` — Starchild Music; SFU ETD21917; CSUMB Adaptive Music):
- **Giriş + Sonsuz Loop + Çıkış (Intro → Loop → Stinger/Outro):**
  - *Intro (4–8 ölçü, tek sefer):* Tonaliteyi ve rengi kurar (Kural 15 burada güvenlidir).
  - *Loop Gövdesi (16–48 ölçü, 40–120 sn):* Başlangıç ve bitiş akoru keskin `V→I` tam kapanışından kaçınır; **Kural 25** (sus2/add9/modal asılı kapanış) ile dikiş görünmezleştirilir. **Kural 22, 31 ve 40 loop gövdesinde YASAKTIR** (`director.py:LOOP_UNSAFE = {22, 31, 40}`, kapsam `lineer` olmalı).
  - *Dikey Katmanlama (Vertical Layering):* Tüm stem'ler (Doku/Pad, Bas, Ritim, Melodi/Üst Katman) aynı BPM, tonalite ve armonik ritimde kilitlidir; oyun durumu yükseldikçe katmanlar eklenir (Katman 1: gerilim 2, Katman 2: gerilim 5, Katman 3: gerilim 8–9).
  - *Yatay Yeniden Sıralama (Horizontal Re-sequencing):* Durum geçişleri (Keşif → Gerilim → Çatışma) yalnızca **ölçü veya cümle sınırında** ve paylaşılan tonalite/tempo ızgarasında yapılır.

---

## 7. Gerçek Müzikte Gözlem (Kulak Paketi — Faz 1.4)

Yazarın 11 parçasının tamamı (`renders/own/t01..t11/`, `tools/listen.py`) ölçüldü ve 11 adet `*_view.png` görsel olarak incelendi (`lab/ears_phase1.md`, 2026-11-25, `ölçüldü`; ajan sesi duymaz, temsilleri okur; son hakem kullanıcının kulağıdır):

- **Kemer (Arch) Kontur Doğrulaması (`t09`):** `t09_view.png` Mel-spektrogramında 600–1024 Hz bandında ~8 saniyelik (4 ölçülük) periyotlarla yükselen-zirveye ulaşan-inen dışbükey kemer konturu çıplak gözle görülmektedir; 0:24–1:42 boyunca tekrar + orta bölümde (0:57) armonik dolgunlaştırma ile yüksek bellek tutunumu üretir (`ölçüldü`).
- **Çok Perdeli Dramatik Ark ve Dinamik Uçurum (`t11`, `t03`, `t08`):** `t11` (225.0 sn, `LRA 13.82 LU`, 18 yapı sınırı) beş perdeli arkı ve 1:45–2:03 arasındaki ~40 dB'lik uçurumuyla (`−22 → −65 dBFS`) lineer formun en güçlü örneğidir. `t08` ise 0:48–1:13 arasında yoğun dokuyu tamamen çekip çıplak darbeler bırakarak Kural 11 negatif alan kontrastını doğrulamıştır (`ölçüldü`).
- **Sahte / Çıplak Açılış (`t04`, `t06`, `t10`):** Üç parçada da ilk 18–22 saniye boyunca yalnız staccato/darbeli çizgi (−45..−90 dBFS sessizlik aralıklarıyla) açılış yapıp ardından tam spektrumlu ansambl girişiyle yüksek ITPRA kontrastı oluşturmaktadır (`ölçüldü`).
- **Düz Yoğunluk ve 4-Akor Tuzağı Uyarıları:** `t05` (`LRA 3.48 LU`) sıkışık enerji bandıyla `FAILURE_MODES #5` riskini, `t01` ve `t10` (`akor_sayisi_farkli = 4`) ise `FAILURE_MODES #2` sınırını göstermektedir (`ölçüldü`). Yeni bestelerde bölüm uzunluklarında 8'in katı dışına çıkmak ve `LRA ≥ 6–12 LU` kontrastı korumak önceliklidir (`sezgisel`).

---

## 8. Kaynakça

- https://davidtemperley.com/wp-content/uploads/2024/06/chiu-temperley.pdf · Adım ataleti (step inertia), yakın aralık eğilimi ve kemer kontur korpus modellemesi (Chiu & Temperley) · erişim: 2026-11-25 · teorik
- https://escholarship.org/content/qt3567q2vf/qt3567q2vf.pdf · Kemer (arch) melodik kontur baskınlığı, ses üretimi ekonomisi ve Shannon entropisi ile kontur yumuşaklığı ölçümü · erişim: 2026-11-25 · teorik
- https://emusicology.org/article/4789/galley/5289/download · Huron (1996) 6.251 melodi üzerinde 9 kontur sınıfı, dışbükey kemer baskınlığı ve FANTASTIC aralık/süre entropi yoğunlukları · erişim: 2026-11-25 · teorik
- https://viva.pressbooks.pub/openmusictheory/chapter/phrase-archetypes-unique-forms · Cümle arketipleri: periyot (antecedent/consequent), tümce (sentence), kadans hiyerarşisi (HC/IAC → PAC) · erişim: 2026-11-25 · teorik
- https://musictheory.pugetsound.edu/mt21c/PeriodForm.html · Paralel ve karşıt periyot yapısı, soru-cevap cümle dengesi · erişim: 2026-11-25 · teorik
- https://mutor-2.github.io/ScienceOfMusic/units/10 · Narmour İma–Gerçekleşme (I-R) modeli, Huron Gap-Fill / Post-Skip Reversal ve beklenti bilişi · erişim: 2026-11-25 · teorik
- https://en.wikipedia.org/wiki/Implication-Realization · Narmour I-R modeli ve Meyer Gestalt ilkeleri, Schellenberg (1997) sadeleştirmesi · erişim: 2026-11-25 · teorik
- https://leonardo.info/reviews_archive/july2007/sweet_zilberg.html · Huron ITPRA beklenti, uyarılma, sürpriz ve öngörülebilirlik psikolojisi çerçevesi · erişim: 2026-11-25 · teorik
- https://music21.org/music21docs/_modules/music21/features/jSymbolic.html · jSymbolic nicel melodi öznitelikleri: Melodic Interval Histogram (M1) ve Repeated Notes (M9) · erişim: 2026-11-25 · teorik
- http://www.doc.gold.ac.uk/isms/m4s/FANTASTIC_docs.pdf · FANTASTIC hesaplamalı melodi analiz aracı: perde/aralık/süre öznitelikleri, kontur ve m-type tekrar ölçütleri · erişim: 2026-11-25 · teorik
- https://viva.pressbooks.pub/openmusictheory/chapter/rhythm-and-meter-in-pop-music · Tresillo (3+3+2) ve çift tresillo (3+3+3+3+2+2) asimetrik ritmik cümle gruplaması · erişim: 2026-11-25 · teorik
- https://starchild.music/blog/how-video-game-music-adapts · Oyun müziğinde yatay yeniden sıralama, dikey katmanlama, stinger ve ölçü/cümle sınırı geçişleri · erişim: 2026-11-25 · teorik
- https://summit.sfu.ca/_flysystem/fedora/2022-11/etd21917.pdf · Adaptif oyun müziğinde dikey katmanlama ve algılanan gerilim eğrisi ilişkisi (SFU tez) · erişim: 2026-11-25 · teorik
- https://digitalcommons.csumb.edu/cgi/viewcontent.cgi?article=2219&context=caps_thes_all · Dikey katmanlama (stem) mimarisi ve etkileşimli oyun döngü tasarımı (CSUMB tez) · erişim: 2026-11-25 · teorik

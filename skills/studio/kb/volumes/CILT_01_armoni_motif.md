# CİLT 1 — Armoni ve Motif

> **Faz:** 1 · **Bağımlılık:** Faz 0 (`tools/midiio.py`, `tools/lint_midi.py`, `tools/intent_to_midi.py`)
> **Sıfır taklit:** Tüm ilkeler soyut armoni kuramı, ses yönlendirme (voice-leading) matematiği ve motif dönüşüm cebirine indirgenmiştir. Her sayısal değer güvenilirlik etiketi taşır (`ölçüldü`, `teorik`, `sezgisel`).
> **Eşlik eden kod & veri:** `tools/motif_ops.py` · `motifs/m01..m05*.json` · **İlgili kurallar:** Kural 10, 20, 24, 25, 28, 40.

---

## 1. Armonik Sözlük: Modal Renkler, Medyantlar, Sus/Add ve Kromatizm

### 1.1 Diyatonik Modların Parlaklık Tayfı (Beşliler Çemberi Sırası)
Yedi diyatonik mod aynı eksen (paralel) üzerinden sıralandığında beşliler çemberi boyunca tek bir karakteristik perde değişikliğiyle parlaktan karanlığa dizilir (`teorik` — Open Music Theory *Diatonic Modes*; Ethan Hein; Master the Score):

| Mod | Yarımses Formülü (eksenden) | Renk Notası | Karakteristik Akor / Kadans | Duygusal Eksen |
|---|---|---|---|---|
| **Lydian** | `0, 2, 4, 6, 7, 9, 11` | `♯4` (`+6` y.s.) | `I – II` (majör II), `Imaj7#11` | Havada, aydınlık, keşif, bilimkurgu meraki |
| **Ionian (Majör)** | `0, 2, 4, 5, 7, 9, 11` | `♮4, ♮7` | `IV – V – I` | Parlak, doğrudan, çözümlü |
| **Mixolydian** | `0, 2, 4, 5, 7, 9, 10` | `♭7` (`+10` y.s.) | `I – ♭VII – IV – I` | Rahat, destansı-sıcak, gevşek otorite |
| **Dorian** | `0, 2, 3, 5, 7, 9, 10` | `♮6` (`+9` y.s.) | `i – IV – i`, `i – ♭VII – i` | Melankolik ama umutlu, gizemli hareket |
| **Aeolian (Doğal Minör)** | `0, 2, 3, 5, 7, 8, 10` | `♭6` (`+8` y.s.) | `i – ♭VI – ♭VII – i` | Ağırlıklı hüzün, dramatik kök |
| **Phrygian** | `0, 1, 3, 5, 7, 8, 10` | `♭2` (`+1` y.s.) | `i – ♭II – i` | Tehdit, gerginlik, klostrofobik karanlık |
| **Locrian** | `0, 1, 3, 5, 6, 8, 10` | `♭2, ♭5` (`+1, +6` y.s.) | `i°` (stabil tonik yok) | Aşırı dengesizlik, geçiş/gerilim katmanı |

**Pratik kural (`teorik`):** Bir modu tek ölçülük dizi gezintisiyle değil, renk notasını içeren **karakteristik akorun** eksen akoruyla çarpışmasıyla (ör. Dorian'da `Cm → F`, Phrygian'da `Cm → D♭`, Lydian'da `C → D`) duyur. Fonksiyonel `V7 → i` kullanımı modun kendine özgü rengini geçici olarak klasik minöre çeker (`teorik`).

### 1.2 Kromatik Medyantlar (Kural 24 Çekirdeği)
Kökleri birbirinden **büyük üçlü (±4 yarım ses)** veya **küçük üçlü (±3 yarım ses)** uzaklıkta olan ve aynı diyatonik dizide bulunmayan akor çiftleridir (`teorik` — Integrated Music Theory; Motifkit; Beyond Music Theory):
- **Tekil Kromatik Medyant (1 ortak ses):** Aynı akor niteliğindeki (majör→majör veya minör→minör) üçlü ilişkileri. Örneğin `C` için `E`, `E♭`, `A♭`, `A`; `Cm` için `E♭m`, `Em`, `A♭m`, `Am` (`teorik`). Bir ses sabit kalırken (ortak ses = *common tone*) diğer iki ses **±1 veya ±2 yarım ses** kayarak uzak tonal renk ile pürüzsüz ses yönlendirmesini birleştirir.
- **Çift Kromatik Medyant (0 ortak ses):** Kökler üçlü uzaklıkta ve akor niteliği zıttır (örn. `C → E♭m` veya `C → A♭m`; `Cm → E` veya `Cm → A`). Maksimum yabancılaşma ve karanlık sinematik kayma üretir (`teorik`).
- **Zincirleme (Neo-Riemannian / hexatonic döngü):** `Cm → E♭m → G♭m` veya `Dm → B♭m → C♯m → Am` gibi ortak ses köprülü üçlü zincirleri fonksiyonel `V–I` çekimi olmadan "askıda sinematik renk" üretir (`teorik`).

### 1.3 Asılı (Sus2 / Sus4) ve Eklemeli (Add9 / Maj7 / m9) Renkler (Kural 25 Çekirdeği)
- **`sus4` (`0, 5, 7`):** Üçlü yerine tam 4'lü geçer; 4. ve 5. dereceler arasındaki **2 yarım seslik** (büyük ikili) sürtünme aşağı doğru `4 → 3` çözülme gerilimi doğurur (`teorik` — Puget Sound *Simple Sus Chords*; Interactive Chord Finder).
- **`sus2` (`0, 2, 7`):** Üçlü yerine büyük 2'li geçer; majör/minör cinsiyeti belirsiz, açık ve havadar bir tını bırakır (`teorik`). Oyun döngülerinde (loop dikişi) kapanış akoru olarak `sus2` kullanmak kesin nokta koymadan başa bağlanmayı kolaylaştırır (`sezgisel`, `intents/_TEMPLATE.json` ile uyumlu).
- **`add9` / `madd9` (`0, 3/4, 7, 14`):** Yedili eklemeden üst kayıtta 9'lu parlaklığı verir; dominant çekişi doğurmadığı için karanlık-hüzünlü atmosferde `m7` veya `7`'den daha nötr ve şeffaf duyulur (`teorik`).
- **Kromatik geçiş sesleri & modal ödünç alma (modal mixture):** Majör tonda paralel minörden `♭VI`, `♭VII`, `iv` ödünç almak (`C → A♭ → B♭ → C`) ya da minör tonda Picardy üçlüsü (`i → I`) veya `♭II` (Neapolitan) kullanmak armonik ağırlığı anlık olarak kaydırır (`teorik`).

**Ne zaman yanlış olur:**
- `sus2` / `sus4` akorları 32 ölçü boyunca hiç 3'lü duyurmadan kullanılırsa tonal odak bulanıklaşır ve dinleyici duygusal ekseni (majör/minör) kaybeder (`sezgisel`).
- Kromatik medyantlar her ölçüde peş peşe yığılırsa `lint_midi.py` `OUT_OF_KEY` (>%8) uyarısı verir ve tonalite çökmesi oluşur (`ölçüldü`, `tools/lint_midi.py`).

---

## 2. Ses Yönlendirme (Voice-Leading) ve Hareket Ölçütleri

İki veya daha fazla sesin birbirine göre hareketi **4 temel sınıfa** ayrılır (`teorik` — Puget Sound *Types of Motion*; Integrated Music Theory):
1. **Ters yönlü hareket (Contrary motion):** İki ses zıt yönlerde gider ($\Delta p_1 \cdot \Delta p_2 < 0$). En yüksek ses bağımsızlığını ve polifonik netliği üretir (**Kural 28**).
2. **Eğik hareket (Oblique motion):** Bir ses sabit kalırken diğeri hareket eder ($\Delta p_1 = 0, \Delta p_2 \neq 0$). Pedal bas (**Kural 20**) ve ortak-sesli medyant (**Kural 24**) temelidir.
3. **Benzer yönlü hareket (Similar / Direct motion):** İki ses aynı yönde ama farklı aralıklarla gider ($\Delta p_1 \cdot \Delta p_2 > 0, \Delta p_1 \neq \Delta p_2$).
4. **Paralel hareket (Parallel motion):** İki ses aynı yönde ve aynı aralık sınıfıyla gider ($\Delta p_1 = \Delta p_2$).

### 2.1 Sayısal Ölçütler ve Linter Koruma Sınırları
- **Paralel tam 5'li (`|p_a - p_b| % 12 == 7`) ve paralel oktav (`0`):** Ses bağımsızlığını eritir (iki iz tek kalın sese kaynar). `tools/lint_midi.py:check_parallels` vuruş bazında paralel 5'lileri (`--strict` ile paralel oktavları da) otomatik yakalar (`ölçüldü`, `tools/lint_midi.py`).
- **Açıkta kalan (gizli/exposed) 5'li ve oktav:** Dış sesler (soprano + bas) benzer yönlü hareketle tam 5'li veya oktava ulaştığında üst ses sıçrama (≥ 3 yarım ses) yapıyorsa ses bağımsızlığı zedelenir; üst ses yanaşık adımla yaklaşmalıdır (`teorik` — Integrated Music Theory Lesson 10b).
- **Ortak ses ve en kısa yol (parsimonious voice-leading):** Akor değişiminde ortak ses aynı izde/oktavda tutulur, hareket eden sesler toplam yarım ses mesafesini en aza indirecek şekilde (±1 veya ±2 y.s.) kaydırılır (`teorik`). `tools/intent_to_midi.py:voice_chord` fonksiyonu bu ilkeyi `prev_voicing` mesafe minimizasyonuyla uygular (`ölçüldü`).
- **Alt kayıt çamurlaşma sınırı (`LOW_MUD`):** **MIDI 55 (G3, ~196 Hz)** altında eşzamanlı **3 veya daha fazla notanın ≤ 7 yarım ses (5'li)** aralığa sıkışması kritik bant çakışması ve bulanıklık üretir (`teorik` / `ölçüldü`, `tools/lint_midi.py:check_low_crowding`). Alt kayıtta açık 5'li/oktav aralığı bırak, yoğun üçlüleri MIDI 57 (A3) üzerine taşı.

---

## 3. Motif DNA Kaydı ve `motifs/` Kütüphanesi

Motif, bir parçanın tüm bölümlerini birbirine bağlayan **1–2 ölçülük** en küçük tanınabilir ritmik ve/veya aralıklı hücredir (`teorik` — Fiveable Unit 6; BYU *Motives and Sequences*). Ajan, notaları ezberlemek yerine **Motif DNA'sını** JSON olarak kaydeder; Kural 10, 16, 20, 27 ve 40 (leitmotif kapanışı) doğrudan bu DNA'yı kullanır.

### 3.1 Standart Motif DNA JSON Şeması (`tools/motif_ops.py:validate_motif`)
```json
{
  "id": "m01_arch_minor",
  "ad": "Kemer Minör Çekirdek",
  "ritim_iskeleti": [1.0, 0.5, 0.5, 1.0, 1.0],
  "aralik_profili": [2, 1, 4, -5],
  "kontur": "yükselen-düşen",
  "onerilen_mod": "aeolian",
  "operatorler_uygulanmis": [],
  "not": "Kısa teorik açıklama (sanatçı/parça adı yasak).",
  "guvenilirlik": "teorik"
}
```
- `ritim_iskeleti`: $N \ge 2$ pozitif nota süresi (dörtlük vuruş cinsinden).
- `aralik_profili`: $N - 1$ (veya döngüsel $N$) ardışık yönlü yarım ses farkı ($\Delta p_i = p_{i+1} - p_i$).
- `kontur`: Otomatik türetilen yön sınıfı (`yükselen`, `düşen`, `yükselen-düşen`, `düşen-yükselen`, `dalgalı`, `yatay`).
- `operatorler_uygulanmis`: Dönüşüm geçmişi izlenebilirliği (hangi bölümde hangi operatör uygulandı).

### 3.2 Çekirdek Soyut Motif Kütüphanesi (`motifs/`)
Faz 1.2 kapsamında 5 soyut, sıfır-taklit çekirdek motif oluşturuldu ve `tools/tests/test_motif_ops.py` + `lint_midi.py` ile doğrulandı (`ölçüldü`):

| Dosya | Ritim İskeleti (vuruş) | Aralık Profili (y.s.) | Kontur | Önerilen Kullanım |
|---|---|---|---|---|
| `motifs/m01_arch_minor.json` | `[1.0, 0.5, 0.5, 1.0, 1.0]` | `[2, 1, 4, -5]` | yükselen-düşen | Ana tema, gap-fill kemer, Kural 10/40 |
| `motifs/m02_dorian_call.json` | `[1.5, 0.5, 1.0, 1.0]` | `[3, 4, 2]` | yükselen | Soru-cevap açılışı (Kural 9), Dorian `#6` |
| `motifs/m03_tresillo_ostinato.json` | `[0.75, 0.75, 0.5, 0.75, 0.75, 0.5]` | `[7, -2, -5, 5, -2]` | dalgalı | 3+3+2 eklemeli ostinato (Kural 1/6) |
| `motifs/m04_suspended_sigh.json` | `[1.5, 0.5, 1.0, 1.0]` | `[5, -1, -2]` | yükselen-düşen | Asılı kapanış (Kural 25), Kural 20 pedal üstü |
| `motifs/m05_phrygian_descent.json` | `[0.5, 0.5, 1.0, 0.5, 1.5]` | `[1, 2, -2, -1]` | yükselen-düşen | Karanlık `♭2` gerilim hücresi, Kural 20/27 |

---

## 4. Motif Dönüşüm Operatörleri ve Python Reçeteleri (`tools/motif_ops.py`)

Altı temel dönüşüm operatörü müzik teorisi tanımlarına birebir uygun olarak `tools/motif_ops.py` içinde gerçeklenmiştir (`teorik` tanımlar: BYU *Motives and Sequences*; Music 231 *Motive Development*; Fiveable):

| Operatör | Matematiksel Tanım | Müzikal İşlev | CLI / Fonksiyon |
|---|---|---|---|
| **Inversion** (Ters Çevirme) | $\Delta p'_i = -\Delta p_i$, $r'_i = r_i$ | Konturu ayna simetrisine çevirir; ritim aynı kaldığı için bellek bağını koparmadan karanlık/ters duygu verir (`CONSTRAINTS #8`). | `mo.inversion(m)` |
| **Retrograde** (Geriden Okuma) | $r' = \text{rev}(r)$, $\Delta p' = -\text{rev}(\Delta p)$ (perdeler $[p_k, \dots, p_0]$) | Cümleyi sondan başa çevirir; köprü ve gizemli geri dönüşlerde kullanılır (`retrograde(retrograde(m)) == m`, `ölçüldü`). | `mo.retrograde(m)` |
| **Augmentation** (Genişletme) | $r'_i = k \cdot r_i$ ($k = 2.0$), $\Delta p' = \Delta p$ | Nota değerlerini ikiye katlar; dorukta anıtsal ağırlık veya outro'da yavaşlama/çözülme üretir. | `mo.augmentation(m, 2.0)` |
| **Diminution** (Daraltma) | $r'_i = k \cdot r_i$ ($k = 0.5$), $\Delta p' = \Delta p$ | Nota değerlerini yarıya indirir; tümce (sentence) devamında ve ön-doruk hızlanmasında aciliyet doğurur. | `mo.diminution(m, 0.5)` |
| **Sequence** (Sekans) | Motifi $S$ kez $\pm T$ yarım ses (veya diyatonik) kaydırarak zincirleme | Gerilim tırmanışı (yükselen sekans `+2`/`+3` y.s.) veya çözülme inişi (`-2` y.s.); genellikle **2–3 basamak** idealdir, 4+ basamak mekanikleşir (`sezgisel`). | `mo.sequence(m, steps=3, transpose_semitones=2)` |
| **Fragmentation** (Parçalama) | Motifin $[a:b]$ alt hücresini (2–3 nota) kesip yineleme | Tümcenin devam bölümünde kadansa doğru ritmik sıkıştırma ve doruk itkisi üretir. | `mo.fragmentation(m, 0, 3, repeat=2)` |

```powershell
# Örnek: m01 motifini ters çevirip C minör kilidinde MIDI üret
python tools/motif_ops.py motifs/m01_arch_minor.json --op inversion --start-pitch 67 --key "C minor" --out recipes/out/m01_inv.mid
```

**Ne zaman yanlış olur:**
- Hem `retrograde` hem `inversion` hem `diminution` aynı anda uygulandığında insan kulağı özgün motifle bağlantıyı kaybeder; bir dönüşüm adımında **en fazla 1–2 operatör** birleştir (`sezgisel`).
- Sekansın aynı aralıkla 4 veya daha fazla kez tekrarlanması mekanik egzersiz hissi verir (`teorik` — BYU *Motives and Sequences*: 2–4 segment, tercihen 3. segmentte kırılma).

---

## 5. Pedal Bas ve Sabit Motif Üzerinde Armonik Yeniden Renklendirme (Kural 20)

**Pedal noktası (pedal point)**, üstteki armoni değişirken genellikle bas sesinde (bazen üst seste *inverted pedal* veya 5'li aralıklı *double pedal*) sabit tutulan sürekli perdedir (`teorik` — Puget Sound *Pedal Point*; LANDR *Suspended Chords*).
- **Mekanizma:** Sabit nota başlangıçta akor sesidir (konsonans), üst akor değiştikçe akor dışı sese dönüşerek (disonans/gerilim) armonik sürtünme yaratır, sonra tekrar konsonansa oturur (`teorik`).
- **Sabit motif reharmonizasyonu:** Üstteki 1–2 ölçülük motifin perdeleri (ör. `G4–A♭4–G4–E♭4`) neredeyse değişmezken alt armoni `Cm → A♭maj7 → Fm9 → E♭maj7/C` (veya kromatik medyant `Cm → E♭m/C → A♭m/C`) arasında kaydırıldığında aynı melodi her ölçüde bambaşka bir duygusal ışık altına girer (`teorik`).
- **Bas sesinde çift kayıt kuralı:** Bas pedalı alt kayıtta (MIDI 36–48) sabit kalırken orta akorlar mutlaka MIDI 57 (A3) üzerinde tutularak `LOW_MUD` önlenir (`ölçüldü`, `tools/lint_midi.py`).

---

## 6. Gerçek Müzikte Gözlem (Kulak Paketi — Faz 1.4)

Yazarın 11 parçasının `analyze_reference.py --own` chroma/akor çıkarımları ve `*_view.png` görselleri incelendi (`lab/ears_phase1.md`, 2026-11-25, `ölçüldü`):

- **Tonalite ve Modal Eğilim:** 11 parçada 6 minör ağırlıklı (`D min ×2`, `B min ×2`, `A min`, `E min`) ve 5 majör/göreli-minör (`F maj ×2`, `C maj`, `G maj`, `D♯ maj/Cm`) dağılım görüldü (`ölçüldü`). `t09` (`E min`, `F–G–Em–Am`) belirgin **Frigyen `♭II` (`F→Em`)** rengi, `t03`/`t04` (`D min`, `B♭–C–Am–Dm` / `B♭–F–E–D`) koyu doğal/modal hareket sergiliyor.
- **Pedal ve Yavaş Armonik Ritim (`t01`, `t08`, `t11`):** `t01` (~14 sn'lik yavaş `F→Dm→Am→C` blokları), `t08` (0:48–1:13 arası sabit `A+E` çift pedalı) ve `t11` (girişte uzun `F/C`, uçurumda tek `C` pedalı) Kural 20'nin portföy estetiğindeki merkezi rolünü kanıtlıyor (`ölçüldü`).
- **Akor Çeşitliliği Yelpazesi:** Portföy `4` farklı akor (`t01`, `t10` — minimalist/meditatif döngü) ile `11–13` farklı akor (`t05`, `t07`, `t11` — sinematik gelişme) arasında geniş bir spektrumda yayılıyor (`ölçüldü`). Yeni parçalarda `FAILURE_MODES #2` (`≤ 4 akor`) eşiğine yalnızca bilinçli minimalist kısıt varsa yaklaşılmalı, gelişme bölümlerinde kromatik medyant (Kural 24) veya modal karışım ile renk genişletilmelidir (`sezgisel`).

---

## 7. Kaynakça

- https://viva.pressbooks.pub/openmusictheory/chapter/intro-to-diatonic-modes-and-the-chromatic-scale · Diyatonik modlar, parlak/karanlık mod ayrımı ve kromatik dizi · erişim: 2026-11-25 · teorik
- https://viva.pressbooks.pub/openmusictheory/chapter/diatonic-modes · Yedi modun derece değişiklikleri ve karakteristik renk notaları · erişim: 2026-11-25 · teorik
- https://www.ethanhein.com/wp/2021/modes-from-light-to-dark-around-the-chromatic-circle · Modların beşliler çemberi üzerinde parlaktan karanlığa sıralanması · erişim: 2026-11-25 · teorik
- https://www.masterthescore.com/article/modes-in-music · Modal karakteristik akorlar (Dorian IV, Phrygian bII, Lydian II, Mixolydian bVII) ve modal kadanslar · erişim: 2026-11-25 · teorik
- https://motifkit.com/chromatic-mediants · Kromatik medyant ilişkileri, tek ortak ses + yarım sesli pürüzsüz ses yönlendirme · erişim: 2026-11-25 · teorik
- https://www.beyondmusictheory.org/chromatic-mediants · Kromatik medyantların fonksiyonel çekim olmadan tonalite genişletmesi ve ortak ses çözülümü · erişim: 2026-11-25 · teorik
- https://intmus.github.io/inttheory19-20/20-advanced-chromatic-techniques/a1-ex-mediantharmonyandIVI.html · Diyatonik, tekil kromatik ve çift kromatik medyant sınıflandırması ve ortak ses sayıları · erişim: 2026-11-25 · teorik
- https://intmus.github.io/inttheory18-19/10-intro-part-writing/b1-part-writing-errors.html · Paralel ve açıkta kalan (similar/exposed) 5'li ve oktav ses yönlendirme kuralları · erişim: 2026-11-25 · teorik
- https://musictheory.pugetsound.edu/mt21c/TypesOfMotion.html · Dört ses hareketi türü: ters (contrary), eğik (oblique), benzer (similar) ve paralel hareket · erişim: 2026-11-25 · teorik
- https://musictheory.pugetsound.edu/mt21c/SimpleSusChords.html · Sus2 ve sus4 akor yapıları, 3'lü ikamesi ve gerilim mekaniği · erişim: 2026-11-25 · teorik
- https://musictheory.pugetsound.edu/mt21c/PedalPoint.html · Pedal noktası (bas, üst ve çift pedal), akor içi/dışı gerilim döngüsü · erişim: 2026-11-25 · teorik
- https://library.fiveable.me/ap-music-theory/unit-6/motive-motivic-pit-transformation/study-guide/z0DJQvgjoByphnhSnztH · Motif tanımı ve dönüşüm operatörleri (inversion, retrograde, augmentation, diminution, fragmentation) · erişim: 2026-11-25 · teorik
- https://www.singanewsong.org/byu/theory/grad_review/Motives%20and%20Sequences.pdf · Motif geliştirme ve 2–4 segmentli sekans ilkeleri · erişim: 2026-11-25 · teorik
- https://acgedumusic.files.wordpress.com/2017/02/motif-development.pdf · On dört motif geliştirme tekniği (fragmentation vs diminution, extension, compression, inversion) · erişim: 2026-11-25 · teorik
- https://interactivechordfinder.com/articles/2026032001-suspended-chords-sus2-sus4-tension · Sus4 (4→3 aşağı çekim) ve Sus2 (nötr/açık boşluk) karşılaştırmalı gerilim tablosu · erişim: 2026-11-25 · teorik

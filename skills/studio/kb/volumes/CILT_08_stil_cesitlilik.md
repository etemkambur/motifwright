# CİLT 8 — Stil Profilleri, Çeşitlilik Denetimi ve Eleştirmen Sistemi

> **Faz:** 3 · **Kapsam:** Stil profili şeması (`styles/`), referans kartından sayısal stil türetme (`analyze_reference.py`), MIR temelli benzerlik/çeşitlilik denetimi (`similarity.py`), portföy kotaları (`director.py`), yapay zeka hata dedektörleri (`FAILURE_MODES.md`) ve taze-bağlam eleştirmen rubriği (`workflows/critique.md`, `TASTE.md`).
> **Güvenilirlik ilkesi:** Her sayı `ölçüldü`, `teorik` veya `sezgisel` etiketi taşır. Sıfır taklit politikası gereği hiçbir sanatçı, grup, parça veya oyun adı kullanılmaz.

---

## 1. Stil Profili Şeması (`styles/`) ve Palet Mantığı

### 1.1 Kural vs. Stil Ayrımı
Bu sistemde **40 Kural Kartı (`RULES/rule_01..40.yaml`)** motor-bağımsız teknik araç kutusudur; **Stil Profili (`styles/<soyut_ad>.yaml`)** ise bu araç kutusundan hangi kuralların önceliklendirileceğini, hangi tempo/tonalite/akor sözlüğünün seçileceğini ve hangi miks sınırlarının geçerli olacağını belirleyen **estetik palettir** (`teorik`).

### 1.2 Kanonik Şema (`styles/_TEMPLATE.yaml`)
Her stil dosyası şu makine-okunur alanları taşır (`ölçüldü` — `styles/_TEMPLATE.yaml`):
- `ad`: Soyut, duygusal/teknik tanımlayıcı ad (ör. `psychedelic_dark_cinematic`, `intimate_chamber_minimal`, `kinetic_hybrid_pulse`; asla sanatçı/oyun markası değil).
- `ozet`: Tek cümlelik duygu, doku ve dinamik özeti.
- `turetildigi_kartlar`: Stil sayısal olarak hangi `reference_cards/*.json` veya `renders/own/*_card.json` analizlerinden çıkarıldıysa bunların listesi.
- `tempo_bpm`: `{min, max, guvenilirlik}` (referans grubunun p10–p90 aralığı veya tasarlanan hedef).
- `tonalite_tercihi`: Tercih edilen mod listesi (`minor`, `dorian`, `phrygian`, `lydian`, `major`, `mixolydian`).
- `armonik_sozluk`: İzin verilen/öncelikli akor sınıfları (`m`, `m7`, `maj7`, `sus2`, `sus4`, `add9`, `maj7#11`, `m9`, `5`).
- `ritim_yogunlugu`: `{onset_per_bar_min, onset_per_bar_max}` (yoğunluk alt/üst penceresi).
- `tipik_kadro`: Enstrüman adından önce **müzikal roller** (`melodi`, `armoni/pad`, `bas/sub`, `ritim/perküsyon`, `doku/ear_candy`).
- `tercih_edilen_kurallar` ve `kacinilacak_kurallar`: `RULES/INDEX.md` numaraları (ör. minimal oda müziğinde Kural 33 ağır bant ezme kaçınılacaklara alınır).
- `miks_hedefleri`: `TARGETS.json` genel projesini tarz gereği esnetebilen stil bazlı LUFS, LRA, `low140_side_to_mid_db_max` ve `piano_bus_hf_above_4k_pct_max` değerleri (Backlog B6 çözümü).
- `yasaklar`: Stil kimliğini bozacak açık sınırlar.

---

## 2. Referans Kartından Sayısal Stil Çıkarma (Sıfır Taklit Akışı)

Kullanıcı bir referans ses dosyası verdiğinde parça/sanatçı adı hiçbir dosyaya yazılmaz; süreç yalnızca sayısal soyutlamayla yürür (`tools/analyze_reference.py`, `workflows/reference-analysis.md`):

1. **Özellik Çıkarımı (`librosa` MIR hattı — McFee vd. 2015 SciPy; CASRAI):**
   - `librosa.beat.beat_track` → `tempo_bpm` ve vuruş zamanları (`ölçüldü`).
   - `librosa.feature.chroma_cqt` → 12 sınıflı **Constant-Q Chroma** vektörü (`ortalama_chroma`) ve Krumhansl–Schmuckler / şablon korelasyonuyla tonalite (`tonic`, `mode`, güven skoru) + ölçülük akor tahmini (`akor_sayisi_farkli`, `akor_dongusu_ilk16`) (`teorik`/`ölçüldü`).
   - `librosa.onset.onset_strength` → vuruş/ölçü başına ritmik yoğunluk (`onset_per_bar`) (`ölçüldü`).
   - `librosa.stft` → 6 bant enerji dağılımı (`sub_<60`, `low_60-250`, `lowmid_250-1k`, `mid_1k-4k`, `high_4k-10k`, `air_>10k`) ve spektral merkez (`spectral_centroid_hz`) (`ölçüldü`).
   - Yapısal yenilik / öz-benzerlik → `yapi_sinirlari_vurus` (`ölçüldü`).
2. **Stile Damıtma (En Az 3 Referans Kartı Önerilir):**
   - `tempo_bpm`: Kartların `p10` ve `p90` değerleri (ör. Faz 0 11-parça Reaper baseline'ı `43.8–172.3 BPM` dağılımını verir, `ölçüldü`).
   - `miks_hedefleri`: `measure.py` çıktılarından `integrated_lufs` p10–p90 (`−22.0 .. −14.0 LUFS`, `ölçüldü`) ve `lra_lu` p10–p90 (`4.0 .. 14.0 LU`, `ölçüldü`).
   - `tercih_edilen_kurallar`: Yüksek `sub_<60` (>%8) + düşük `high_4k` (<%0.05) → Kural 3, 19, 21; yüksek `lra_lu` (>10 LU) → Kural 2, 7, 11; dar `acor_sayisi_farkli` + uzun blok → Kural 20.

**Ne zaman yanlış olur:** Tek bir referans parçanın tüm değerlerini birebir kopyalayıp daraltılmış şablon (ör. `tempo: 92–92`, tek tonalite) yapmak stil değil taklit üretir; her stil profilinde en az `≥ 25 BPM` tempo aralığı ve `≥ 2` mod bulunmalıdır (`sezgisel`).

---

## 3. Çeşitlilik ve Benzerlik Denetimi (MIR Özellikleri)

### 3.1 Literatür Temeli: Armoni vs. Tını Benzerliği
Müzik Bilgi Erişimi (MIR) araştırmaları iki parçanın benzerliğini tek bir sayıya indirgemenin yetersiz olduğunu gösterir (`teorik` — TISMIR 2025; Ellis 2007 Columbia; Hu/Dannenberg CMU WASPAA 2003; Pachet 2002):
- **Chroma (CQT / CENS) Kosinüs Benzerliği:** Oktavdan bağımsız 12 yarım ses sınıfı dağılımını yakalar; armonik/melodik örtüşmede MFCC'den çok daha yüksek doğruluk verir (`MRR = 0.950` chroma vs. `0.213` MFCC, `teorik` — CMU WASPAA 2003):
  $$\cos(\mathbf{c}_a, \mathbf{c}_b) = \frac{\mathbf{c}_a \cdot \mathbf{c}_b}{\|\mathbf{c}_a\|_2 \, \|\mathbf{c}_b\|_2}$$
- **Spektral / Tınısal Mesafe (Bant L1 & MFCC):** Enstrümantasyon ve miks parlaklık profilini ölçer (`teorik` — Ellis 2007; CUHK MIR):
  $$d_{L1}(\mathbf{b}_a, \mathbf{b}_b) = \sum_{k=1}^{6} |b_{a,k} - b_{b,k}|$$
- **Kalite-Çeşitlilik (Quality-Diversity) Çerçevesi:** Üretken müzik değerlendirme literatürü, tekil kalite metriklerinin yanında çıktı kümesi içi çeşitliliğin (Self-BLEU benzeri n-gram ayrışması, tonal/ritmik yayılım ve intihal/tekrar denetimi) birlikte ölçülmesini zorunlu kılar (`teorik` — ArXiv 2506.05104; ICLR 2022 ML-Eval; USC AI Music Evaluation).

### 3.2 `tools/similarity.py` Beş Ölçütlü Çift Denetimi (`ölçüldü`)
Sistemdeki deterministik benzerlik denetçisi (`tools/similarity.py`) her parça çifti `(A, B)` için 5 bağımsız ölçütü puanlar (`ölçüldü`):
1. **Tempo yakınlığı (`tempo_yakin`):** $\min(|T_A - T_B|, |2T_A - T_B|, |T_A - 2T_B|) \le 3\text{ BPM}$ (yarı-hız / çift-hız taklitlerini de yakalar).
2. **Aynı tonalite (`ayni_tonalite`):** `(tonic_A, mode_A) == (tonic_B, mode_B)`.
3. **Chroma kosinüs (`chroma_cos`):** $\cos(\mathbf{c}_A, \mathbf{c}_B) > 0.92$.
4. **Spektral bant L1 mesafesi (`bant_l1`):** $\sum |b_{A,k} - b_{B,k}| < 8.0$ (yüzde puan).
5. **Akor kümesi Jaccard (`akor_jaccard`):** $|C_A \cap C_B| / |C_A \cup C_B| > 0.70$.

**Reddetme eşiği:** 5 ölçütten **`≥ 3` eşleşme** → `ÇOK BENZER` (`exit code 1`, `ölçüldü`). İki parça aynı albümde veya oyun portföyünde bu eşiği aşarsa üst katmanda (brief / tonalite / tempo / kadro) ayrıştırılır.

---

## 4. Portföy Kotaları ve Kısıtlama Kartları (`director.py` & `CONSTRAINTS.md`)

### 4.1 `tools/director.py portfolio` & `usage` Kotaları (`ölçüldü`)
11 parçalık bir oyun/albüm portföyünün homojenleşmesini önlemek için `director.py` şu sert ve yumuşak kotaları uygular (`ölçüldü` — `tools/director.py`):
- **Tonalite kotası (HATA):** Aynı tonalite portföyde **en fazla 3 parçada** (`n <= 3`) kullanılabilir.
- **Tempo + Tonalite çarpışması (UYARI):** İki parça hem aynı tonalitede hem de `|tempo_A - tempo_B| <= 3 BPM` olamaz.
- **Kural kümesi Jaccard (UYARI):** İki parçanın seçilen kural kümeleri **> %60** örtüşüyorsa homojenlik uyarısı verilir.
- **Açılış enstrümanı kotası (UYARI):** `≥ 4` parçalık portföyde aynı açılış enstrümanı parçaların **> %40**'ında yer alamaz (`FAILURE_MODES #1` koruması).
- **Parça başı kural bütçesi (HATA):** `4 ≤ birincil_kurallar ≤ 6`, en az bir `parca_ozel: true` imza kuralı, `K14 + K15 ≤ 2`, `K2 ≤ 2`, `K7 ≤ 2`, loop gövdesinde `K22 / K31 / K40` yasak (`LOOP_UNSAFE`).
- **Kural kullanım raporu (`director.py usage`):** Portföyün ≥ %60'ında tekrarlanan kuralları "her yerde" ve hiç dokunulmayanları "hiç kullanılmadı" olarak bayraklar.

### 4.2 Alışkanlık Kırıcı Kısıtlama Kartları (`CONSTRAINTS.md`)
Üretken sistemlerin güvenli ortalamaya çökmesini (mode collapse / konformizm — TISMIR 2020) engellemek için her parça `index = seed % 24` deterministik kuralıyla `CONSTRAINTS.md` içinden **bir kısıtlama kartı** çeker (`ölçüldü`). Örnekler: "İlk 16 ölçüde davul yok" (#1), "Tonik akor ilk 24 ölçüde duyulmaz" (#3), "Hiçbir bölüm 8 ölçünün katı değil" (#7), "Stereo ilk yarı mono, ikinci yarı geniş" (#11).

---

## 5. `FAILURE_MODES.md` — 15 Hata ve Otomatik Dedektör Matrisi

| # | Belirti | Katman | Otomatik / Manuel Dedektör | Eşik (`ölçüldü` / `sezgisel`) |
|---|---|---|---|---|
| 1 | Her parça piyanoyla başlar | Brief/Kadro | `director.py portfolio` | Açılış enstrümanı `> %40` (`ölçüldü`) |
| 2 | Hep 4 akorluk döngü | Armoni | `analyze_reference.py` | `akor_sayisi_farkli ≤ 4` (`ölçüldü`) |
| 3 | Her kadans fazla çözülmüş | Armoni/Form | `director.py usage` + K25/K40 kontrolü | Kapanış sınıfı dağılımı (`sezgisel`) |
| 4 | Velocity düz | Performans | `lint_midi.py` (`FLAT_VELOCITY`) | İz velocity $\sigma < 3.0$ (`ölçüldü`) |
| 5 | Yoğunluk sabit | Form/Dinamik | `measure.py` + `director.py` | `LRA < 4.0 LU` / eğri `max−min < 5` (`ölçüldü`) |
| 6 | Hep aynı ton/tempo | Brief/Portföy | `director.py portfolio` | Aynı tonalite `> 3`; `±3 BPM` + aynı ton (`ölçüldü`) |
| 7 | Tam grid, insan yok | Performans | `lint_midi.py --stage humanized` | 1/16 grid oturuşu `> %98` (`TOO_QUANTIZED`, `ölçüldü`) |
| 8 | Her şey 8'in katında değişir | Form/Aranje | `analyze_reference.py` (`yapi_sinirlari_vurus`) | 8/16 katı oranı `> %90` (`sezgisel`) |
| 9 | Kural şişmesi (12 kural) | Aranje | `director.py validate` | Birincil kural `∉ [4, 6]` (`ölçüldü`) |
| 10 | Homojen parçalar | Portföy | `similarity.py` | 5 ölçütten `≥ 3` (`ölçüldü`) |
| 11 | Sahte çeşitlilik (aynı form) | Form | Eleştirmen rubriği (`/critique`) | Bölüm uzunluk haritası kıyası (`sezgisel`) |
| 12 | Melodi düz / sabit aralık | Melodi | `melody_metrics.py` (Cilt 7) | Kontur çeşitliliği & aralık histogramı (`ölçüldü`) |
| 13 | Bas çamuru / tiz sertliği | Miks | `measure.py` + `lint_midi.py` (`LOW_MUD`) | `low140_S/M > -20 dB`, `piano hf>4k > %0.05` (`ölçüldü`) |
| 14 | Loop dikişinde tık | Oyun/Loop | `make_loop.py` (`--verify`) | Dikiş tık/slope + OGG `TP ≤ -1.0 dBTP` (`ölçüldü`) |
| 15 | Uydurma kesinlik | Bilgi hijyeni | `verify_phase.py` + `CONVENTIONS.md` | Her sayıda `ölçüldü`/`teorik`/`sezgisel` etiketi |

---

## 6. Eleştirmen Rubriği (`workflows/critique.md`) ve Zevk Hafızası (`TASTE.md`)

### 6.1 Taze Bağlam ve Kanıt Zorunluluğu
Besteleyen oturum kendi çıktılarına karşı doğrulama yanlılığı taşır. Bu nedenle `/critique` taze bir eleştirmen bakışıyla (veya bağımsız alt-ajan/oturumla) yürütülür (`workflows/critique.md`):
- **9 Değerlendirme Boyutu (her biri 0–10, 1–2 cümle kanıtlı gerekçe):**
  1. Motif belirginliği (`melody_metrics.py` / `midi_view.py`)
  2. Gerilim-çözülme dengesi (`gerilim_egrisi` + `measure.py` LRA / enerji eğrisi)
  3. Doku çeşitliliği (`midi_view.py` aktif iz haritası + spektrogram)
  4. Enerji eğrisi doruğu (`*_view.png` + `crest_factor_db`)
  5. Armoni ilginçliği (`akor_sayisi_farkli`, modal/medyant renkler)
  6. İnsan performansı hissi (`lint_midi --stage humanized`, grid sapması μ/σ, CC1)
  7. Miks netliği (`measure.py`: LUFS, TP, mono fold loss, `low140_S/M`, bant yüzdeleri)
  8. Klişe / yapay zeka kalıbı riski (`FAILURE_MODES.md` 15 madde taraması)
  9. Diğer parçalara benzerlik (`similarity.py` skoru)
- **Kanıtsız puanlama yasağı:** İlgili ölçüm dosyası üretilmemişse puan verilmez, `"kanıtsız"` yazılır.
- **Katman disiplini (en fazla 3 somut düzeltme):** Her öneri hangi katmana (brief → form → armoni → melodi → aranje → performans → miks) ait olduğunu yazar. Üst katman sorunu (ör. zayıf form veya tekdüze armoni) alt katman yamasıyla (miks EQ/reverb) örtülmez.

### 6.2 `TASTE.md` Zevk Hafızası Döngüsü
Metrikler teknik geçerliliği garantiler; müzikal estetikte **son hakem daima kullanıcıdır**. Her dinleme kapısında (20–30 sn eskiz veya tam render) kullanıcının onay/ret kararı ve kendi cümleleriyle gerekçesi `TASTE.md` tablosuna tek satır olarak işlenir. Her 5 kayıtta bir "Damıtılmış profil" (en fazla 10 madde) güncellenir ve sonraki tüm brief/intent kararlarında öncelikli bağlam olur.

---

## 7. Gerçek Müzikte Gözlem (11 Parça Portföy Çeşitlilik Denetimi)

Faz 1 (`renders/own/t01..t11/*_card.json`) ve `lab/baseline.json` verileri üzerinde `similarity.py` ve `director.py` ölçütleriyle yapılan çapraz gözlem (`ölçüldü`, 2026-11-25):
- **Tonalite ve tempo yayılımı:** 11 mevcut parça 8 farklı tonaliteye (`F maj`, `D min`, `B min` ×2; `C maj`, `G maj`, `A min`, `E min`, `D♯ maj` ×1) yayılmış durumda → tonalite kotası (`≤ 3`) tam uyumlu (`ölçüldü`). Ancak `t03, t04, t08` 152 BPM çevresinde kümeleniyor; yeni portföy planlamasında (`TRACK_BRIEFS/t01..t11.yaml`) 66–136 BPM arası daha dengeli bir dağılım hedeflenmiştir.
- **Spektral benzerlik uyarısı:** Tüm 11 parçada 4 kHz üstü enerjinin `%0.002–%0.041` aralığında yoğunlaşması sıcak/koyu ortak imzayı güçlendiriyor ancak `bant_l1 < 8` eşiğine yaklaşan çiftlerde ayrışmayı korumak için tempo, tonalite, açılış enstrümanı ve `parcaya_ozel_kural` çeşitliliği kritik rol oynuyor (`ölçüldü`).

---

## 8. Kaynakça

1. https://transactions.ismir.net/articles/10.5334/tismir.341 · Kültürlerarası müzik benzerliği: CENS chroma, Krumhansl–Schmuckler tonalite, MFCC/spektral özellikler ve kosinüs benzerliği · erişim: 2026-11-25 · teorik
2. https://www.cs.cmu.edu/~rbd/papers/waspaa03alignment.pdf · Çok sesli ses eşleştirmede chroma vektörlerinin MFCC'ye üstünlüğü (MRR 0.950 vs 0.213) · erişim: 2026-11-25 · teorik
3. https://www.ee.columbia.edu/~dpwe/pubs/Ellis07-timbrechroma.pdf · Tını (MFCC) ve armonik (chroma) özelliklerinin bağımsızlığı ve birleştirilmesi · erişim: 2026-11-25 · teorik
4. https://www.francoispachet.fr/wp-content/uploads/2021/01/pachet-02g.pdf · Global tını benzerliği modelleri ve ses içeriği temelli mesafe ölçümleri · erişim: 2026-11-25 · teorik
5. http://www.cse.cuhk.edu.hk/~chuckjee/aist2010/lec/aist2010-04-mir.pdf · MIR özellik taksonomisi: spektral merkez, flux, düzlemsellik, MFCC ve harmonik oranlar · erişim: 2026-11-25 · teorik
6. https://arxiv.org/html/2411.00195v1 · MFCC, chroma, spektral kontrast ve zamansal özelliklerle içerik değerlendirme ve kosinüs benzerliği · erişim: 2026-11-25 · teorik
7. https://arxiv.org/html/2506.05104v2 · Üretken müzik değerlendirme taraması: özgünlük, çeşitlilik, intihal denetimi ve referanssız içsel metrikler · erişim: 2026-11-25 · teorik
8. https://ml-eval.github.io/assets/pdf/A_Quality_Diversity_Based_Evaluation_Strategy_For_Symbolic_Music_Generation.pdf · Sembolik müzik üretiminde Kalite-Çeşitlilik (Quality-Diversity) ve Self-BLEU benzeri çeşitlilik analizi · erişim: 2026-11-25 · teorik
9. https://www.themoonlight.io/en/review/survey-on-the-evaluation-of-generative-models-in-music · Üretken müzik değerlendirme çerçeveleri (SPECS, tekrarlılık, müzik teorisi kurallarına uyum) · erişim: 2026-11-25 · teorik
10. https://libguides.usc.edu/c.php?g=1484824&p=11089329 · Yapay zeka müzik değerlendirme ölçütleri: melodik tutarlılık, ritmik kesinlik, çeşitlilik ve yaratıcılık · erişim: 2026-11-25 · teorik
11. https://transactions.ismir.net/articles/10.5334/tismir.93 · İnsan-YZ ortak bestecilikte özgünlük, intihal sınırı ve istatistiksel konformizm gerilimi · erişim: 2026-11-25 · teorik
12. https://proceedings.scipy.org/articles/Majora-7b98e3ed-003.pdf · `librosa` Python MIR mimarisi (`chroma_cqt`, `melspectrogram`, `beat_track`, `tonnetz`) · erişim: 2026-11-25 · teorik
13. https://librosa.org/doc/0.10.2/index.html · `librosa` 0.10.x resmi dokümantasyon: özellik çıkarımı, tempo/vuruş ve yapısal bölümleme · erişim: 2026-11-25 · teorik
14. https://casrai.org/guides/librosa · Constant-Q dönüşümü (CQT), logaritmik müzik oktav çözünürlüğü ve `onset`/`hpss` analizi · erişim: 2026-11-25 · teorik

# CİLT 5 — Orkestrasyon, Artikülasyon ve İnsan Performansı

> **Faz:** 3 · **Kapsam:** Enstrüman aralıkları ve topluluk yazımı, yaylı/nefesli artikülasyonu, CC1/CC11 nefes eğrileri, REAPER 7.86 tempo haritası / rubato, insan performansı mikro-zamanlama araştırmaları, hayalet vuruş / velocity şekillendirme ve Faz 0 lab ölçümlerinden (`lab/velocity_table.json`, `lab/cc_response.json`) türetilen telafi tabloları.
> **Güvenilirlik ilkesi:** Her sayı `ölçüldü`, `teorik` veya `sezgisel` etiketi taşır. Sıfır taklit ilkesi gereği hiçbir sanatçı, parça veya oyun adı geçmez.
> **Bağlı kurallar:** Kural 30 (mikro-zamanlama), Kural 31 (tempo haritası), Kural 32 (hayalet vuruş & aksan), Kural 40 (çözülme kapanışı) · **Araç:** `tools/humanize.py`

---

## 1. Enstrüman Aralıkları ve Orkestrasyon Yazım Kuralları

### 1.1 Harmonik Seri Boşluklaması (Acoustic Spacing)
Orkestral dokunun temizliği, seslerin dikey aralığının doğal doğuşkanlar (overtone) serisine uyumuna bağlıdır (`teorik` — Open Music Theory):
- **Alt kayıt (C1–G3 / MIDI 24–55):** Dalga boyu uzun ve düşük bant yoğunluğu maskelemeye açık olduğundan komşu sesler arası **oktav (12 yarım ses) veya tam beşli (7 yarım ses)** bırakılır (`teorik`). `lint_midi.py` içindeki `LOW_MUD` denetimi MIDI 55 altında ≤ 7 yarım ses aralığında ≥ 3 eşzamanlı notayı uyarır (`ölçüldü` — `tools/lint_midi.py`).
- **Orta kayıt (G3–G4 / MIDI 55–67):** Viyola, 2. keman, korno ve tenor trombonun oturduğu çekirdek gövdedir; 4'lü, 5'li veya açık 3'lü aralıklarla yoğunluk taşınır (`teorik`).
- **Üst kayıt (G4 üstü / MIDI ≥ 67):** Yüksek frekansların yönlü ve kısa dalga boylu yapısı nedeniyle 3'lü, hatta 2'li yakın seslendirmeler (close voicing) çamurlaşmadan tınlar (`teorik`).

### 1.2 Beş Parçalı Yaylı Dengesi, Divisi ve Katlama
Standart senfonik yaylı dağılımı yaklaşık **16–14–12–10–8** (1. Keman – 2. Keman – Viyola – Çello – Kontrbas) oranındadır; alt çalgıların doğal rezonans fazlalığı bu kademeli sayıyla dengelenir (`teorik` — Motifkit; Orchestration Analysis):
- **Unison katlama (bölüm içi):** Çoklu çalgıcının mikro-perde ve faz farkları solo tınıyı homojen, sıcak bir topluluk dokusuna dönüştürür (`teorik` — Orchestration Analysis).
- **Farklı çalgı unisonu:** Gereksiz unison katlama renkleri matlaştırır; yalnızca belirgin tını rengi (ör. solo çello A teli + viyola topluluğu) veya hacim hedefi varsa uygulanır (`teorik` — Alan Belkin).
- **Divisi vs. Double-Stop:** Beşten fazla yaylı sesi gerektiğinde durumların **%90'ında** (`sezgisel` — Timusic) çift ses (double-stop) yerine **divisi** seçilir. 1. keman mümkün olduğunca tek çizgi (unison) korunur; ek armoni sesleri 2. keman, viyola veya çellonun ikiye bölünmesiyle (`div. a2`) sağlanır (`teorik`).
- **Üçlü katlama yasağı:** Temel durumdaki üçlü akorda üçlü dereceyi gereksiz katlamak entonasyon gerginliği ve parlak dengesizlik yaratır; öncelikle kök, sonra beşli katlanır (`teorik` — Open Music Theory).

### 1.3 Bakır Nefesli ve Koro Dengesi
- **Bakır dinamik denklemi:** Forte pasajlarda klasik orkestrasyon dengesi **`1 trompet ≈ 1 trombon ≈ 2 korno`** kuralıyla özetlenir (`teorik` — Jools Scott / klasik orkestrasyon prensibi).
- **Korno köprüsü:** Korno (F'de transpoze, yazılanın tam 5'li altı tınlar) tahta üflemeliler ile bakırlar arasında doğal tını köprüsüdür; pratik aralık **B1–F5** (MIDI 35–77; VPO3 SFZ `[35, 77]` `ölçüldü`) (`teorik`/`ölçüldü`).
- **Trompet ve Trombon:** B♭ trompet pratik aralığı **E3–B♭5** (MIDI 52–82; güvenli melodi C4–G5, `teorik`; VPO3 `[54, 84]`, VSCO-2-CE `[52, 84]` `ölçüldü`). Tenor trombon 7 sürgü pozisyonuyla aynı doğuşkan üzerinde en fazla **artık 4'lü (6 yarım ses)** glissando yapabilir (`teorik` — Timbre & Orchestration Resource).
- **Koro (SATB) tessitura ve formants:** Rahat aralıklar Soprano `C4–A5` (60–81), Alto `G3–D5` (55–74), Tenor `C3–A4` (48–69), Bas `E2–C4` (40–60) (`teorik` — Songscription). Koro kaynaşması (blend) ünlülerin F1/F2 formantlarının hizalanmasına dayanır; solo şarkıcılardaki ~3 kHz şarkıcı formantı koroda ortalama yalnızca **+1.4 dB** görece artışla yumuşatılır (`teorik` — KTH Speech Lab 1987).

### 1.4 Faz 3 Çalgıları Özet Aralık Tablosu
| Enstrüman | Pratik MIDI Aralığı | Güvenilirlik | Banka (VPO3 / VSCO-2-CE) Aralığı (`ölçüldü`) | Temel Rol |
|---|---:|---|---|---|
| **Viyola** | `48–91` (C3–G6) | `teorik` | VPO3 `[48, 93]` · VSCO `[48, 86]` | İç armoni gövdesi, hüzünlü melodi |
| **Çello** | `36–84` (C2–C6) | `teorik` | VPO3 `[36, 81]` · VSCO `[36, 77]` | Bas temeli + lirik tenor melodi |
| **Korno** | `35–77` (B1–F5) | `ölçüldü` / `teorik` | VPO3 `[35, 77]` · VSCO `[33, 77]` | Sıcak armoni pedalı, kahramanlık çağrısı |
| **Trompet** | `52–82` (E3–B♭5) | `teorik` | VPO3 `[54, 84]` · VSCO `[52, 84]` | Keskin doruk melodisi, sordino renk |
| **Trombon** | `40–72` (E2–C5) | `teorik` | VPO3 `[40, 77]` · VSCO `[34, 70]` | Korale ağırlığı, koyu bakır temeli |
| **Koro (SATB)** | `43–84` (G2–C6) | `ölçüldü` / `teorik` | VPO3 Mixed `[43, 84]` (Erkek `[43, 66]`, Kadın `[67, 84]`) | Formant pedalı, ruhani katman |
| **Yaylı Topluluğu** | `24–103` (C1–G7) | `ölçüldü` / `teorik` | VPO3 All-Strings `[24, 105]` | Tam spektrumlu orkestral omurga |

**Ne zaman yanlış olur:** Dört sesli piyano akorunu doğrudan çello veya viyola izine kopyalamak, alt kayıtta 3'lü yığmak (`LOW_MUD`) veya koroda nefes boşluğu bırakmadan 16 ölçülük kesintisiz akor tutmak mekanik ve çalınamaz sonuç verir.

---

## 2. Artikülasyon ve CC1 / CC11 Nefes Eğrileri

### 2.1 Velocity vs. Sürekli Denetleyiciler (CC1 & CC11)
SFZ spesifikasyonunda kısa/vurmalı çalgılar `amp_veltrack` (`Amplitude(dB) = 20·log10(v²/127²)`) ile başlangıç hızından yönetilirken, yaylı ve üflemeli uzun notalar (sustain/legato) nota başladıktan sonra da nefes/yay basıncı değiştirdiği için **CC1 (Modulation / Dinamik katman geçişi: `xfin_locc1` / `xfout_locc1`)** ve **CC11 (Expression / Alt ses ölçekleyici)** kullanır (`teorik` — SFZ Format; Motifkit; Modwheel):
- **Kısa artikülasyonlar** (staccato, spiccato, pizzicato, vurmalı): Dinamik → **Note-On Velocity**.
- **Uzun artikülasyonlar** (sustain, legato, tremolo, koro): Tını + dinamik → **CC1**, ince cümle şekillendirme / denge → **CC11** (veya VPO3/VSCO-2-CE gibi CC11'in bağlı olmadığı SFZ yamalarında REAPER Volume Envelope).

### 2.2 Bu Makinedeki SFZ Bankalarının Gerçek CC Davranışı (`ölçüldü`)
Faz 0.6 lab ölçümü (`lab/cc_response.json`, 2026-11-25, REAPER 7.86 + Sforzando 2.1.2.3) kritik donanım gerçeklerini ortaya koymuştur:
1. **VPO3 `*-PERF.sfz` yamaları:** `CC1` güçlü ve sürekli bir dinamik kontrolüdür:
   - `1st-violin-SEC-PERF.sfz`: `CC1 (0→127)` **+33.53 dB** (`−60.25 → −26.72 dBFS`), onset `1009 → 28.4 ms` (`ölçüldü`).
   - `flute-SOLO-PERF.sfz`: `CC1 (0→127)` **+28.24 dB** (`−51.64 → −23.40 dBFS`), onset `97.9 → 23.0 ms` (`ölçüldü`).
   - **Ancak `CC11` her ikisinde de etkisizdir** (`−0.08 dB` ve `+0.53 dB`, `ölçüldü`). Bu nedenle VPO3 `*-PERF.sfz` izlerinde nefes eğrisi **birincil olarak `CC1`'e** yazılır; ek ince seviye kontrolü gerekiyorsa REAPER `Volume` zarfı kullanılır.
2. **VPO3 `*-normal-mod-wheel.sfz` tuzağı:** `1st-violin-SEC-normal-mod-wheel.sfz` yamasında `CC1` ses seviyesini değiştirmez (`−0.44 dB`, `ölçüldü`), aksine `ampeg_attack` süresini **27.3 ms → 135.0 ms** yavaşlatır (`ölçüldü`). Dinamik kreşendo için bu yama değil `*-PERF.sfz` seçilir.
3. **VSCO-2-CE yamaları:** `ViolinEnsSusVib.sfz` hem `CC1` hem `CC11`'de **0.00 dB** tepkisizdir (`ölçüldü`). VSCO-2-CE uzun notalarında nefes eğrisi için REAPER iz ses otomasyonu (`Volume Envelope`) veya `VPO3 *-PERF.sfz` tercih edilir.

### 2.3 Asimetrik Nefes Eğrisi Modeli
İnsan cümlesi simetrik sinüs gibi yükselip inmez (`teorik` — Motifkit):
- **Cümle tepe konumu:** Genellikle cümle süresinin **%55–%68** noktasında zirve yapar; çıkış yavaş, iniş nispeten hızlıdır (`sezgisel` / `teorik`).
- **Uç değer sınırı:** Sürekli notalarda `CC1 = 0` sessizliğe veya yama kopmasına yol açabilir; VPO3 PERF'te pratik çalışma bandı **`CC1 ∈ [28, 118]`** (`ölçüldü` — `cc_response.json`'da CC1 ≤ 16 eşik altında kalıyor).
- **Cümle sonu nefes düşüşü:** İki cümle arasında 1/8–1/4 vuruşluk kısa aralık ve `CC1` değerinde **%15–25** yumuşak geri çekilme üflemeli/yaylı geçişini canlandırır (`sezgisel`).
- **Çalışan reçete:** `tools/humanize.py` içindeki `generate_breath_cc()` fonksiyonu her uzun nota/cümle grubuna asimetrik kemer `CC1` (ve isteğe bağlı `CC11`) noktaları üretir.

---

## 3. Rubato ve Tempo Haritası Yazımı (REAPER 7.86 & Kural 31)

### 3.1 Güç Yasası Ritardando ve Cümle Kemeri
Ampirik performans araştırmaları (Friberg & Sundberg 1999; Berndt 2009; Honing 2005; UvA MMM-2003) insan performansındaki yavaşlamaların doğrusal olmadığını kanıtlar (`teorik`):
- **Güç yasası modeli (Final Ritardando):** Koşan bir bedenin duruş kinematiğine benzer biçimde tempo cümle sonuna yaklaştıkça artan ivmeyle düşer (`teorik` — KTH Kural Sistemi):
  $$v(x) = \left(1 + (q^3 - 1)\,x\right)^{1/3} \quad \text{veya S-eğrisi: } s(u) = 3u^2 - 2u^3,\; u \in [0,1]$$
  Burada $x \in [0,1]$ geçiş içindeki normalize konumdur (`teorik`).
- **İç ritardando vs. final ritardando:** Parça içi köprü yavaşlamaları daha yumuşak eğrili (SD ≈ %17), final kapanış yavaşlamaları daha belirgin kuadratik/S-eğrili (SD ≈ %14) ve kararlıdır (`teorik` — Berndt 2009).
- **Cümle kemeri (Tempo Arch):** Müzisyenler yeni cümlenin ilk yarısında hafifçe hızlanıp (%2–5), kadansa yaklaşırken yavaşlar (%5–15) (`teorik` — PMC5047881; UvA MMM-2003).
- **1/f Fraktal Tempo Dalgalanması:** Profesyonel piyanistlerin vuruşlar arası süre (IBI) dizileri beyaz gürültü değil **uzun erimli `1/f` (pembe gürültü) korelasyonu** gösterir (`teorik` — PMC4151502). Bu nedenle `humanize.py` içindeki mikro-tempo veya sürüklenme gürültüsü bağımsız rastgele sıçramalar yerine yumuşatılmış/korelasyonlu adımlar kullanır.

### 3.2 REAPER 7.86 ve SMF Tempo Haritası Yazımı
- **REAPER API (`ölçüldü`/`teorik` — REAPER SDK):**
  `SetTempoTimeSigMarker(proj, -1, timepos, measurepos, beatpos, bpm, timesig_num, timesig_denom, lineartempo)` (`lineartempo=True` doğrusal rampa; S-eğrisi için 1/4 veya 1/2 vuruş aralıkla örneklenmiş ardışık işaretçiler yazılır).
- **Timebase uyarısı:** MIDI ve ses öğelerinin tempo eğrisini bozulmadan izlemesi için REAPER proje/öğe zaman tabanı `Beats (position, length, rate)` veya ses için `Beats (auto-stretch at tempo changes)` olmalıdır (`teorik` — Sound On Sound; Peter Jazz).
- **SMF (MIDI) tarafı:** `tools/midiio.py` Track 0 içinde `FF 51 03` (`tempo_changes=[(tick, bpm), ...]`) olaylarını deterministik olarak yazar (`ölçüldü`).
- **Kural 31 sınırları:** Geçiş süresi **2–8 ölçü** (`sezgisel`), S-eğrisi monoton (geri zıplama yok), **oyun içi loop gövdesinde YASAK** (`loop_modu: uygun_degil` — `director.py` `LOOP_UNSAFE = {22, 31, 40}` ile zorunlu kilitli, `ölçüldü`). Reçete: `recipes/rule_31.py`.

---

## 4. El Mikro-Zamanlaması ve İnsan Performansı Araştırmaları (Kural 30)

### 4.1 Psikoakustik Algı Eşikleri ve Ampirik Bulgular
İnsan performansındaki mikro-zamanlama (grid'den milisaniye düzeyinde sapma) üzerine ampirik çalışmalar net sınırlar çizer (`teorik`):
- **Fark etme eşiği:** Genel dinleyici **20–30 ms** üstü sapmaları bilinçli algılarken, eğitimli müzisyenler **5–10 ms** sapmaları duyabilir (`teorik` — GMTH; Music Perception).
- **Asimetri kuralı (Erken vs. Geç):** Frühauf, Kopiez & Platz (2013, `N=93`, `−25, −15, 0, +15, +25 ms`) çalışmasında **erken vuruşlar (rushed, negatif ms)** aynı büyüklükteki **geç vuruşlardan (laid-back, pozitif ms)** anlamlı derecede daha olumsuz puanlanmıştır; ayrıca trampet (snare) sapmaları bas davula kıyasla daha hassas algılanır (`teorik` — SAGE *Musicae Scientiae* 2013).
- **Kabul edilebilir groove penceresi:**
  - Caz üçlüsünde dinleyiciler **< 19 ms** mikro-zamanlama sapmalarını tam kuantilemeye yeğlemiştir (`teorik` — Hofmann vd. 2017 / Stanford CCRMA).
  - Bas-davul ortak kaymasında **24 ms'ye kadar** kayma groove derecesini bozmazken, tek başına trampet bozulması veya **> 40–50 ms** abartılı sapmalar groove algısını hızla düşürür (`teorik` — Senn vd. 2016 PMC5050221; Frontiers in Psychology 2017).
- **İki bileşenli insan zamanlama gürültüsü:** KTH sistemi insan zamanlama sapmasını (a) kısa erimli Gaussian motor gecikmesi ($\sigma \approx 6\text{–}14\text{ ms}$) ve (b) uzun erimli sürüklenme (`1/f` drift) olarak ikiye ayırır (`teorik` — Berndt 2009; PMC4151502).

### 4.2 Zorunlu Uygulama Sırası (Kural 30)
`RULES/CONFLICTS.md` sıra kuralı #1 kesindir:
1. **ÖNCE Örnek Bankası Atak Telafisi (Negatif Kayma):** Yavaş atak yapan SFZ yamalarının (ör. VPO3 1. Keman sustain medyan **127.96 ms**, Çello solo **44.63 ms**, Flüt **62.99 ms** — `ölçüldü`) notaları erken tetiklenerek akustik zirvenin vuruşa oturması sağlanır. (Not: Negatif gecikme velocity'ye göre değiştiğinden orta dinamik medyan değeri esas alınır; MIDI başlangıcı `tick < 0` olamayacağı için parça 1 ölçülük hazırlık/pre-roll boşluğuyla veya `max(0, tick)` kırpmasıyla yönetilir.)
2. **SONRA Stilistik Laid-Back / İnsan Mikro-Zamanlaması:** Yalnızca melodi, üst armoni, trampet/perküsyon veya solo çalgılara uygulanır.
   - **Bas + Kick kilitli (lock) katmanlar:** Laid-back **0 ms** (sadece ≤ ±4 ms çok dar motor titreşimi, `sezgisel`).
   - **Laid-back (Kural 30 hedefi):** `+15..+35 ms` pozitif ortalama (`sezgisel`; erken eşik güvenliği için psikoloji literatüründeki `≤ 35–40 ms` üst sınırıyla uyumlu, `teorik`) + Gaussian $\sigma \approx 5\text{–}9\text{ ms}$ (kırpılmış, `seed` deterministik).
   - **Loop dikişi koruması:** Loop başı/sonu sınırındaki ilk ve son vuruşlara kümülatif kayma yazılmaz; kayma sıfıra çekilir (Kural 30 `loop_modu: dikkat`).

**Ne zaman yanlış olur:** Atak telafisi yapılmadan 128 ms yavaş kemana +25 ms laid-back eklenirse toplam gecikme **+153 ms** olur ve müzik "sarhoş/sıcak" değil doğrudan "ritimden kopmuş/hatalı" duyulur (`ölçüldü` + `teorik`). Reçete: `recipes/rule_30.py` ve `tools/humanize.py`.

---

## 5. Hayalet Vuruşlar ve Velocity Şekillendirme (Kural 32)

### 5.1 Çift Tepeli Velocity Dağılımı ve Metrik Hiyerarşi
Mekanik MIDI'nin en yaygın hatası düz velocity'dir (`FAILURE_MODES #4`: `lint_midi.py` `FLAT_VELOCITY` eşiği $\sigma < 3$, `ölçüldü`). İnsan çalgıcılar rastgele değil, metrik ve cümle hiyerarşisine göre vurur (`teorik` — StartCue; Sound & Design; Leicester Drum School):
- **4/4 metrik ağırlık şablonu:** Vuruş 1 (güçlü) > Vuruş 3 (yarı güçlü) > Vuruş 2 & 4 (zayıf / backbeat aksanı) > Ara 1/8 ve 1/16'lar (hayalet vuruşlar).
- **Kural 32 çift tepeli (bimodal) yapı:**
  - **Aksan tepesi:** `velocity ∈ [95, 110]` (`sezgisel`; lab tablosuyla `dBFS` karşılığı doğrulanır).
  - **Hayalet (ghost) tepesi:** `velocity ∈ [22, 38]` — ancak **yalnızca ilgili SFZ enstrümanının bu aralıkta duyulabilir ve kararlı çıktığı lab verisiyle doğrulandıysa** (`ölçüldü`).
  - **Hedef akustik kontrast:** Aksan ve hayalet vuruş arasında ölçülen seviye farkı **≥ 12 dB** (`ölçüldü` kabul kriteri).

### 5.2 Lab Tablosu Zorunluluğu ve Monotonluk Tuzakları (`ölçüldü`)
`lab/velocity_table.json` (2026-11-25) incelendiğinde her enstrümanın `v=22..38` aralığında aynı davranmadığı görülür:
- **SSO Grand Piano (`sso_grand_piano`):** `v=32` → `−44.91 dB` (RMS 500 ms), `v=96` → `−26.19 dB`, `v=112` → `−24.15 dB`. Fark **+18.7..+20.8 dB** (`ölçüldü`) → Kural 32 için ideal ve monoton (`velocity_monoton_artiyor: true`).
- **VSCO Upright Piano (`vsco_upright_piano`):** `v=32` → `−42.16 dB`, `v=96` → `−22.52 dB`, fark **+19.64 dB** (`ölçüldü`), monoton `true`.
- **VPO3 Violin Sec Pizz (`vpo3_violin_sec_pizz`):** `v=32` → `−49.19 dB`, `v=96` → `−29.45 dB`, fark **+19.74 dB** (`ölçüldü`), monoton `true`.
- **SSO Marimba (`sso_marimba_hits`):** `v=32` → `−49.87 dB` (`onset_ms: null`, −40 dBFS eşiğinin altında ama duyulur), `v=96` → `−26.92 dB`, fark **+22.95 dB** (`ölçüldü`), hayalet vuruş için `v=34..42` güvenli tabandır.
- **DİKKAT — Monotonluk kırılan 3 yama (`ölçüldü`, Backlog B7):**
  1. `vpo3_clarinet_solo_sustain`: `v=64 (−32.32 dB)` → `v=80 (−34.05 dB)` düşüş (`−1.73 dB`).
  2. `vsco_flute_susvib`: `v=48 (−43.88 dB)` → `v=64 (−48.03 dB)` düşüş (`−4.15 dB`).
  3. `vsco_violin_ens_pizz`: `v=112 (−28.52 dB)` → `v=127 (−34.47 dB)` düşüş (`−5.95 dB`! Aksan tavanı `v ≤ 110` tutulmalıdır).

**Ne zaman yanlış olur:** Velocity→dB tablosu kontrol edilmeden `v=16` hayalet notalar yazıldığında (ör. `sso_marimba_hits` `−63.7 dBFS` veya `vpo3_violin_sec_sustain` `−66.6 dBFS`) hayalet vuruşlar tamamen duyulmaz olur; ya da `vsco_violin_ens_pizz`'de `v=127` yazıldığında aksan bir alt katmandan **6 dB daha kısık** çalar (`ölçüldü`). Reçete: `recipes/rule_32.py`.

---

## 6. Lab Ölçümlerinden Telafi Tabloları (`ölçüldü`, 2026-11-25)

Aşağıdaki tablo `lab/velocity_table.json` (13 enstrüman × 8 velocity = 104 WAV) ve `lab/cc_response.json` (4 enstrüman × 18 adım = 72 WAV) ölçümlerinin doğrudan `tools/humanize.py` telafi motoruna aktarılan kanonik özetidir:

| Lab Kimliği | Medyan Onset (ms) | Onset Min–Max (ms) | Önerilen Telafi (ms) | Dinamik Aralık (dB) | Monoton | CC1 Yanıtı (dB) | Kural 30 / 32 Notu |
|---|---:|---|---:|---:|:---:|---:|---|
| `sso_grand_piano` | `1.45` | `0.34–6.62` | `0` | `34.98` | Evet | — | Anlık atak; K32 ideal (`v32→v104 ≈ +20 dB`) |
| `sso_marimba_hits` | `1.46` | `1.38–12.22` | `0` | `39.12` | Evet | — | Anlık atak; hayalet alt sınır `v ≥ 34` |
| `vsco_upright_piano` | `4.58` | `2.99–11.32` | `-5` | `36.00` | Evet | — | Sıcak keçe/upright; K32 güvenli |
| `vsco_violin_ens_pizz` | `2.04` | `0.98–84.69` | `0` | `40.38` | **Hayır** | — | **v ≤ 110 tavanı şart** (`v127` −6 dB düşer) |
| `vpo3_violin_sec_pizz` | `17.78` | `9.82–29.77` | `-15` | `38.77` | Evet | — | Temiz pizzicato; K32 güvenli |
| `vsco_cello_ens_susvib` | `8.39` | `1.97–532.56` | `-10` (≥v64) | `45.74` | Evet | `0.00` (tahm./VSCO) | `v≤48`'de 332–533 ms çok geç başlar |
| `vpo3_cello_solo_sustain` | `44.63` | `30.59–114.65` | `-45` | `36.73` | Evet | `PERF` kullan | Lirik çello için `-45 ms` telafi |
| `vsco_flute_susvib` | `47.94` | `43.27–64.13` | `-45` | `26.84` | **Hayır** | `0.00` (VSCO) | `v48→v64` çukuru; yerine VPO3 PERF seç |
| `vpo3_flute_solo_sustain` | `62.99` | `53.61–330.95` | `-60` | `35.73` | Evet | `+28.24` (`PERF`) | `PERF` yamasında `CC1` ile nefes eğrisi |
| `vpo3_oboe_solo_sustain` | `70.14` | `31.29–215.42` | `-70` | `35.36` | Evet | `PERF` kullan | Orta-yavaş atak; `-70 ms` telafi |
| `vsco_violin_ens_susvib` | `91.95` | `49.50–891.52` | `-90` | `39.15` | Evet | `0.00` | CC tepkisiz → REAPER Volume Envelope |
| `vpo3_clarinet_solo_sustain` | `94.26` | `68.93–316.44` | `-90` | `34.89` | **Hayır** | `PERF` kullan | `v64→v80` −1.73 dB kırılmasına dikkat |
| `vpo3_violin_sec_sustain` | `127.96` | `64.88–699.93` | `-125` | `36.44` | Evet | `+33.53` (`PERF`) | En yavaş yaylı; mutlaka `-125 ms` telafi |

> **SFZ Header Atak Tahminleri (Lab'da henüz render edilmeyen Faz 3 bakır/koro/viyola için `ampeg_attack` taraması — `lab/sfz_vpo3.json`, `ölçüldü`):**
> - VPO3 `viola-SEC-sustain`: `ampeg_attack = 0.60 s` (pratik telafi başlangıcı `-90..-120 ms` `sezgisel`).
> - VPO3 `french-horn-SEC-sustain`: `ampeg_attack = 0.40 s` (telafi `-70..-100 ms` `sezgisel`; `staccato`: `0.03 s` → `-15 ms`).
> - VPO3 `trumpet-SEC-sustain` / `trombone-SEC-sustain`: `ampeg_attack = 0.30 s` (telafi `-55..-80 ms` `sezgisel`; `staccato`: `0.03 s` → `-15 ms`).
> - VPO3 `choir-MIXED-sustain`: `ampeg_attack = 0.625 s`, `choir-MIXED-PERF`: `1.50 s` (telafi `-120..-180 ms` `sezgisel`).

---

## 7. Gerçek Müzikte Gözlem (Kulak Paketi & Portföy Kalibrasyonu)

Faz 1 (`lab/ears_phase1.md`) ve Faz 3 (`lab/ears_phase3.md`) analizlerinde 11 mevcut parçanın (Reaper referans sürümü, `ölçüldü`) performans göstergeleri incelenmiştir:
- **Dinamik nefes genişliği (LRA):** 11 parçada medyan LRA **7.15 LU** (`3.48–13.82 LU` aralığı), crest factor medyan **19.13 dB** (`16.03–24.55 dB`, `ölçüldü`). `t11` (13.82 LU, 24.55 dB crest) ve `t03` (12.22 LU) canlı orkestral nefes ve dinamik uçurum hissi verirken, `t05` (3.48 LU) aşırı düz dinamikle yorucu kalmaktadır.
- **Kapanış ve kalıcı iz (Kural 40 gözlemi):** `t11` parçasının 2:49–3:45 arasındaki iki aşamalı soyulması ve açılış pedal/motifine tek enstrümanla dönüşü, Kural 40'ın psikolojik çözülme etkisini doğrudan örneklemektedir (`ölçüldü` + `sezgisel`).
- **İnsanlaştırma kalibrasyonu:** `lab/ears_phase3.md` içinde ham vs. `tools/humanize.py` karşılaştırması ile grid sapması ($\mu$, $\sigma$) ve velocity $\sigma$ varsayılanları portföyün ortalama crest/dinamik profiliyle eşleştirilmiştir.

---

## 8. Kaynakça

1. https://viva.pressbooks.pub/openmusictheorycopy/chapter/core-principles-of-orchestration · Harmonik seri boşluklaması, alt kayıtta geniş aralık ve üçlü katlama kuralları · erişim: 2026-11-25 · teorik
2. https://orchestrationanalysis.online/4-orchestration-methods-doublings · Yaylılarda unison katlama, oktav katlama ve dikey/yatay doku ayrımı · erişim: 2026-11-25 · teorik
3. https://alanbelkinmusic.com/orchestration-basic-notions-pt-1 · Gereksiz unison katlamanın rengi matlaştırması ve tını dengesi ilkeleri · erişim: 2026-11-25 · teorik
4. https://www.timusic.net/debreved/dived-and-conquer · Yaylılarda divisi (%90 tercih) vs double-stop ve 1. kemanın unison korunması · erişim: 2026-11-25 · sezgisel
5. https://motifkit.com/instrument-families · Standart senfonik yaylı bölüm sayıları (16-14-12-10-8) ve aile rolleri · erişim: 2026-11-25 · teorik
6. https://joolsscott.co.uk/orchestration · Bakır nefesli denge denklemi (1 trompet = 1 trombon = 2 korno) ve çalgı rolleri · erişim: 2026-11-25 · teorik
7. https://timbreandorchestration.org/isfee/extreme-orchestration/brass/trombone · Trombon 7 sürgü pozisyonu, artık 4'lü glissando sınırı ve sordino tınısı · erişim: 2026-11-25 · teorik
8. https://www.songscription.ai/blog/arrange-a-song-for-choir · SATB koro pratik aralıkları (S: C4–A5, A: G3–D5, T: C3–A4, B: E2–C4) · erişim: 2026-11-25 · teorik
9. https://www.speech.kth.se/qpsr/1987/1987_28_4_043-055.pdf · Koro şarkıcılarında formant frekansları ve 3 kHz bandında +1.4 dB görece artış · erişim: 2026-11-25 · teorik
10. https://motifkit.com/midi-expression · MIDI CC1 (dinamik/tını) vs CC11 (seviye) ayrımı ve asimetrik nefes eğrileri · erişim: 2026-11-25 · teorik
11. https://modwheel.net/guides/understanding-midi-ccs · Orkestral örnek bankalarında CC1 dinamik katman geçişi ve velocity/CC rol dağılımı · erişim: 2026-11-25 · teorik
12. https://sfzformat.com/legacy · SFZ v1/v2 `amp_veltrack` (20 log(127²/v²)) ve `xfin_loccN`/`xfout_loccN` CC crossfade spesifikasyonu · erişim: 2026-11-25 · teorik
13. https://sfzformat.com/opcodes/ampeg_attack · SFZ `ampeg_attack` ve Sforzando (ARIA) doğrusal atak / üstel sönüm zarf davranışı · erişim: 2026-11-25 · teorik
14. https://www.reaper.fm/sdk/reascript/reascripthelp.html · REAPER ReaScript `SetTempoTimeSigMarker` API imzası ve `lineartempo` parametresi · erişim: 2026-11-25 · teorik
15. https://www.extremraym.com/cloud/reascript-doc · REAPER `SetTempoTimeSigMarker` (ptidx=-1 ile yeni nokta ekleme) ve tempo haritası referansı · erişim: 2026-11-25 · teorik
16. https://www.soundonsound.com/techniques/tempo-mapping · REAPER tempo haritalama ve zaman tabanı (timebase) disiplini · erişim: 2026-11-25 · teorik
17. https://continuum-hypothesis.com/music/kth.pdf · KTH müzik performansı kural sistemi ve Friberg & Sundberg (1999) final ritardando güç yasası modeli · erişim: 2026-11-25 · teorik
18. http://vc.cs.ovgu.de/assets/publications/2009/Berndt_2009_Mostly.pdf · İfadeli zamanlama: Gaussian motor gürültüsü + uzun erimli drift, iç/final ritardando SD (%17 vs %14) · erişim: 2026-11-25 · teorik
19. https://pmc.ncbi.nlm.nih.gov/articles/PMC4151502 · İnsan müzik performansında vuruşlar arası sürelerde 1/f fraktal tempo dalgalanması · erişim: 2026-11-25 · teorik
20. https://journals.sagepub.com/doi/10.1177/1029864913486793 · Frühauf vd. (2013): −25..+25 ms mikro-zamanlama deneyi, erken/geç asimetrisi ve trampet hassasiyeti · erişim: 2026-11-25 · teorik
21. https://pmc.ncbi.nlm.nih.gov/articles/PMC5050221 · Senn vd. (2016): Uzman performans mikro-zamanlamasının groove algısına etkisi ve aşırı sapma eşiği · erişim: 2026-11-25 · teorik
22. https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2017.01709/full · Senn vd. (2017): Bas-davul 24 ms kayma toleransı vs tekil trampet bozulmasının olumsuz etkisi · erişim: 2026-11-25 · teorik
23. https://support.musio.com/hc/en-us/articles/29974944680855-Using-Negative-Track-Delays-For-Instrument-Lag-Latency · Örnek bankası atak gecikmesi için negatif iz gecikmesi (negative track delay) yöntemi · erişim: 2026-11-25 · teorik
24. https://www.startcue.io/learn/midi/velocity-humanize · Metrik aksan hiyerarşisi, hayalet vuruş velocity ayrımı ve rastgele gürültüden kaçınma · erişim: 2026-11-25 · sezgisel
25. https://leicesterdrumschool.co.uk/what-are-ghost-notes · Hayalet vuruş fiziği (baget yüksekliği/hız ilişkisi) ve groove dolgusu işlevi · erişim: 2026-11-25 · teorik

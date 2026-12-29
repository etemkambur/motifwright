# CİLT 6 — Donanım, Örnek Bankası ve Eklenti Haritası

> Faz 0 çıktısı · Son güncelleme: 2026-11-25 · Tüm ölçümler bu makinede yürütüldü.
> Her sayı güvenilirlik etiketi (`ölçüldü`, `teorik`, `sezgisel`) taşır. Sanatçı/parça/oyun adı içermez.

---

## 1. Ortam Kaydı ve İki Python Ayrımı

Bu kurulumda **harici Python** (analiz, MIDI derleme, lint, ölçüm, görselleştirme) ile **REAPER içi betik ortamı** birbirinden tamamen ayrıdır (`ölçüldü`, 2026-11-25):

| Bileşen | Yol / Sürüm | Rol ve Durum | Etiket |
|---|---|---|---|
| Harici Python | `3.12.10` (64-bit, Microsoft Store `WindowsApps\...\python.exe`) | Tüm `tools/*.py` ve `recipes/*.py` komutları | `ölçüldü` |
| Python paketleri | `numpy 2.5.5`, `scipy 1.18.1`, `pyyaml 6.0.4`, `librosa 1.0.1`, `matplotlib 3.11.2` | Ölçüm, SFZ tarama, özellik kartı ve PNG spektrogram | `ölçüldü` |
| REAPER | `7.86` (`C:\Program Files\REAPER (x64)\reaper.exe`, 64-bit) | DAW, çevrimdışı `-renderproject`, canlı FX/parametre sorgusu | `ölçüldü` |
| REAPER ReaScript Python | `reaper.ini` içinde `pythonlibdll` tanımlı değil (yapılandırılmamış) | Harici Python paketleri REAPER içinden çağrılmaz | `ölçüldü` |
| REAPER Lua / MCP Köprüsü | `%APPDATA%\REAPER\Scripts\__startup.lua` → `reaper_mcp_bridge.lua` v1.11.0 | Canlı FX parametre okuma (`TrackFX_GetParamName`/`GetParam`) ve otomasyon | `ölçüldü` |
| Sforzando VST3 | `C:\Program Files\Common Files\VST3\sforzando.vst3` (v2.1.2.3) | SFZ 2.0 örnek oynatıcı (ARIA motoru) | `ölçüldü` |
| CHOWTapeModel VST3 | `C:\Program Files\Common Files\VST3\CHOWTapeModel.vst3` (v2.11.4) | Fiziksel manyetik bant doygunluğu ve wow/flutter | `ölçüldü` |
| TAL-U-No-62 VST2 | `C:\Program Files\Common Files\VST3\TAL-U-No-62.dll` (64-bit) | 6-sesli polifonik analog sentezleyici | `ölçüldü` |
| Cockos ReaPlugs | `C:\Program Files\REAPER (x64)\Plugins\FX\` (`reaeq`, `reacomp`, `reaverbate`, `realimit`) | EQ, dinamik, yankı, tavan sınırlayıcı | `ölçüldü` |
| CLI `ffmpeg` | PATH'te **yok** (`C:\Program Files\REAPER (x64)\Plugins\FFmpeg.dll` yalnızca REAPER dahili) | `measure.py --ogg` kayıplı encode sonrası true peak adımı atlanır | `ölçüldü` |
| Birim testleri | `python -m unittest discover -s kb/tools/tests` → **38/38 OK** | Tüm araç zinciri doğrulandı | `ölçüldü` |

**Ne zaman yanlış olur:** Harici Python paketlerini (`numpy`, `scipy`, `librosa`) ReaScript içinden `import` etmeye çalışmak veya değerlendirme penceresi kapatılmadan canlı MCP çağrısı göndermek zaman aşımına düşer. Çevrimdışı toplu render için `reaper.exe -nosplash -ignoreerrors -renderproject <proje.rpp>` değerlendirme penceresini beklemeden çalışır (`ölçüldü`).

---

## 2. Referans Baseline Ölçümü (4 Varyasyon Karşılaştırması)

Mevcut portföyün 4 farklı üretim evresindeki 11'er parçalık (toplam 44 WAV) ses seti birbirine karıştırılmadan `tools/measure.py` ile ölçülmüştür (`lab/baseline.json`, 2026-11-25, `ölçüldü`):

| Varyasyon (`n=11`) | Integrated LUFS (`p10 / med / p90`) | LRA LU (`p10 / med / p90`) | True Peak (dBTP) | Crest med (dB) | `<140 Hz` S/M (`med / p90`, dB) | Mono fold (`med / p10`, dB) | Korelasyon (`min / med`) |
|---|---|---|---|---|---|---|---|
| İlk Sürüm | −15.89 / −13.05 / −10.48 | 2.24 / 6.17 / 13.81 | −1.30 | 13.44 | −26.98 / −21.74 | −0.17 / −0.28 | +0.87 / +0.92 |
| SuperCollider v1 | −18.08 / −15.84 / −13.63 | 4.65 / 10.94 / 15.01 | −0.99 | 17.85 | −13.73 / −3.98 | −0.81 / −2.05 | +0.25 / +0.66 |
| SuperCollider v2 | −16.47 / −14.29 / −12.59 | 3.44 / 9.18 / 15.05 | −0.99 | 16.47 | −11.41 / −9.38 | −0.45 / −1.22 | +0.51 / +0.81 |
| **Reaper (baz)** | **−21.93 / −17.89 / −13.96** | **3.84 / 7.15 / 13.50** | **−0.99 .. −0.96** | **19.13** | **−22.91 / −15.53** | **−1.55 / −2.44** | **+0.13 / +0.40** |

### Baseline Analizinden Çıkan Kritik Bulgular (`ölçüldü`)
1. **True Peak ihlali (örnekler arası taşma):** `SuperCollider v1`, `SuperCollider v2` ve `Reaper` varyasyonlarının **tamamında** sample peak −1.0 dBFS'ye yaslandığı için 4× aşırı örneklemeli True Peak **−0.99 ile −0.96 dBTP** arasında ölçülmüş ve `<= -1.00 dBTP` kuralını 0.01–0.04 dB aşmıştır. Çözüm: `ReaLimit` tavanını **−1.2 dBTP** (veya True Peak modu açık −1.0 dBTP) ayarlamak.
2. **Reaper varyasyonunda alt-bant stereo ve mono toplama riski:** `Reaper` setinde medyan mono toplama kaybı **−1.55 dB** (p10 **−2.44 dB**, en kötü **−2.49 dB**), en düşük korelasyon **+0.13** ve p90 `<140 Hz` yan/orta oranı **−15.53 dB** (en kötü **−15.15 dB**) ölçüldü. Bu bulgu, `base_project.RPP` Master zincirine Kural 38 (`KanakaMSEncoder1 → ReaEQ Side HPF → KanakaMS5`) kilidinin neden zorunlu olduğunu doğrudan kanıtlar.
3. **Önerilen `TARGETS.json` eşikleri (Reaper bazlı, kullanıcı onayı bekler):** `integrated_lufs: [-22.0, -14.0]`, `lra_lu: [4.0, 14.0]` (`ölçüldü` baseline p10–p90 yuvarlaması; onay gelmeden `TARGETS.json` değiştirilmez).

---

## 3. SFZ Örnek Bankası Haritası

`tools/lab_scan_sfz.py` üzerinde iki ayrıştırıcı hatası düzeltildikten (`<global>` başlığının `<control>/default_path` değerini silmemesi ve SFZ v2 `#define`/`#include` makrolarının yerinde açılması) sonra üç ana banka diskten taranmıştır (`ölçüldü`, 2026-11-25):

| Banka | Klasör | JSON Çıktısı | SFZ Dosyası | Toplam Bölge | Eksik Örnek | Öne Çıkan Özellikler |
|---|---|---|---:|---:|---:|---|
| SSO | `C:\SoundBanks\SSO` | `lab/sfz_sso.json` | 4 | 602 | **0** | Grand Piano: 358 bölge, 6 velocity katmanı, `[21, 108]`, `ampeg_attack=0.0005-0.2 s` · Marimba Hits: 183 bölge · Concert Harp: 21 bölge |
| VPO3 | `C:\SoundBanks\VPO3` | `lab/sfz_vpo3.json` | 454 | 29.993 | **0** | Tam orkestra (Strings/Brass/Woodwinds/Percussion); `*-sustain`, `*-pizzicato`, `*-PERF` (CC1 dinamik), `*-normal-mod-wheel` (CC1 atak) |
| VSCO-2-CE | `C:\SoundBanks\VSCO-2-CE` | `lab/sfz_vsco2ce.json` | 75 | 3.163 | **0** | Çok katmanlı yaylı/nefesli/piyano (`VSUpright1` 5 katman, `CelloEnsSusVib` 4 katman, `FluteSusVib` 3 katman); ancak 0 adet CC1/CC11 opcode'u |

Ek kurulu bankalar (Faz 1+ enstrüman kartlarında değerlendirilmek üzere diskte mevcut, henüz taranmadı): özel SFZ klasörü (4 özel SFZ), `C:\SoundBanks\Jazz_Piano`, `C:\SoundBanks\Turkish_Ethnic`, `C:\SoundBanks\Orchestral_Cinematic`, `C:\SoundBanks\General` (`ölçüldü`).

**Ne zaman yanlış olur:** SFZ dosyasında `ampeg_attack=0.001` yazması gerçek işitsel atağın 1 ms olduğu anlamına gelmez; örnek WAV dosyasının kendi yay çekme (bowing) yükselmesi 80–130 ms sürebilir. Her zaman Bölüm 4–5'teki render ölçümlerine güvenilir.

---

## 4. Velocity → dB Tablosu ve Monotonluk Analizi

REAPER 7.86 + Sforzando 2.1.2.3 çevrimdışı render hattında 13 temsilci enstrüman için 8 velocity adımı (`16, 32, 48, 64, 80, 96, 112, 127`; toplam 104 WAV, 44.1 kHz 16-bit) üretilmiş ve `tools/lab_analyze_notes.py` ile ilk 500 ms RMS (dBFS) ve onset gecikmesi ölçülmüştür (`lab/velocity_table.json`, 2026-11-25, `ölçüldü`, onset eşiği −40 dBFS):

| Enstrüman Kimliği | Banka | Test Notası | Dinamik Aralık (dB) | Monoton Artıyor mu? | Onset Medyan (ms) | Onset Min–Maks (ms) | Kural 30 Önerilen Ön-Kaydırma |
|---|---|---:|---:|:---:|---:|---|---|
| `sso_grand_piano` | SSO | C4 (60) | 34.98 | Evet | **1.45** | 0.91–5.83 | 0 ms (`ölçüldü`) |
| `sso_marimba_hits` | SSO | C4 (60) | 39.12 | Evet | **1.46** | 0.43–2.36 | 0 ms (`ölçüldü`) |
| `vsco_violin_ens_pizz` | VSCO-2-CE | A4 (69) | 40.38 | **Hayır** | **2.04** | 0.88–32.02 | 0–5 ms (`ölçüldü`) |
| `vsco_upright_piano` | VSCO-2-CE | C4 (60) | 36.00 | Evet | **4.58** | 3.74–12.83 | 0–5 ms (`ölçüldü`) |
| `vsco_cello_ens_susvib` | VSCO-2-CE | C3 (48) | 45.74 | Evet | **8.39** | 5.26–128.82 | −10..−40 ms (düşük vel'de yavaş) |
| `vpo3_violin_sec_pizz` | VPO3 | A4 (69) | 38.77 | Evet | **17.78** | 12.18–31.11 | −15 ms (`ölçüldü`) |
| `vpo3_cello_solo_sustain` | VPO3 | C3 (48) | 36.73 | Evet | **44.63** | 19.66–105.62 | −45 ms (`ölçüldü`) |
| `vsco_flute_susvib` | VSCO-2-CE | C5 (72) | 26.84 | **Hayır** | **47.94** | 25.06–95.33 | −45 ms (`ölçüldü`) |
| `vpo3_flute_solo_sustain` | VPO3 | C5 (72) | 35.73 | Evet | **62.99** | 34.10–139.02 | −60 ms (`ölçüldü`) |
| `vpo3_oboe_solo_sustain` | VPO3 | C5 (72) | 35.36 | Evet | **70.14** | 37.82–157.89 | −70 ms (`ölçüldü`) |
| `vsco_violin_ens_susvib` | VSCO-2-CE | A4 (69) | 39.15 | Evet | **91.95** | 31.38–159.37 | −90 ms (`ölçüldü`) |
| `vpo3_clarinet_solo_sustain` | VPO3 | C4 (60) | 34.89 | **Hayır** | **94.26** | 37.98–194.22 | −90 ms (`ölçüldü`) |
| `vpo3_violin_sec_sustain` | VPO3 | A4 (69) | 36.44 | Evet | **127.96** | 65.24–226.44 | −125 ms (`ölçüldü`) |

### Kritik Bulgular (`ölçüldü`)
- **Onset yöntemi notu:** Eşik mutlak **−40 dBFS** seçildiğinden, çok düşük velocity'de (`v16`, `v32`) sesin −40 dBFS'yi geçmesi fiziksel başlangıçtan daha geç kaydedilir (ör. `vsco_cello_ens_susvib` medyan 8.39 ms iken düşük vel'de 128.82 ms). Kural 30 telafisinde ana çalım bandı (`v64–v96`) medyan değeri baz alınmalıdır.
- **Monotonluk kırılmaları (Kural 32 tuzağı):** `vpo3_clarinet_solo_sustain`, `vsco_flute_susvib` ve `vsco_violin_ens_pizz` velocity artarken belirli katman geçişlerinde veya round-robin (`amp_random`) etkisinde ≥ 0.5 dB düşüş göstermektedir. Bu 3 enstrümanda ince dinamik kreşendolar yalnızca velocity adımlarıyla değil, hacim/CC1 otomasyonu ile desteklenmelidir.

---

## 5. CC1 (Mod Wheel) ve CC11 (Expression) Yanıt Ölçümü

Sabit `velocity=96`, 1.8 sn nota ve 0.4–1.6 sn sabit gövde penceresinde 4 temsilci enstrüman için CC1 ve CC11 değerleri `0, 16, 32, 48, 64, 80, 96, 112, 127` adımlarında taranmıştır (`lab/cc_response.json`, 72 WAV, 2026-11-25, `ölçüldü`):

| Enstrüman | CC1 Seviye Δ (0→127) | CC1 Centroid (Hz) | CC1 Onset (ms) | CC11 Seviye Δ (0→127) | Operasyonel Sonuç |
|---|---:|---|---|---:|---|
| `vpo3_violin_sec_perf` | **+33.53 dB** (−60.25→−26.72) | 2457–2727 | 1009→28.4 | −0.08 dB | **Nefes/kreşendo için CC1 kullan**; CC11 etkisiz |
| `vpo3_violin_sec_modwheel` | −0.44 dB | 2474–2495 | **27.3→135.0** | +1.01 dB | **CC1 yalnızca atak süresini uzatır**; seviye değiştirmez |
| `vpo3_flute_solo_perf` | **+28.24 dB** (−51.64→−23.40) | 2104–2271 | 97.9→23.0 | +0.53 dB | **Nefes/kreşendo için CC1 kullan**; CC11 etkisiz |
| `vsco_violin_ens_susvib` | **0.00 dB** | 2679.6 (sabit) | 80.54 (sabit) | **0.00 dB** | **CC1 ve CC11 tamamen tepkisiz**; yalnızca velocity + REAPER Volume Envelope çalışır |

**Ne zaman yanlış olur:** VSCO-2-CE yamalarına CC1/CC11 nefes eğrisi yazmak çıktıda 0.00 dB fark üretir. VPO3 `*-normal-mod-wheel` yamalarında CC1'i yükseltmek sesi açmaz, tersine atağı 27 ms'den 135 ms'ye yavaşlatır (`ölçüldü`). Dinamik nefes eğrisi gerektiren yaylı/nefeslilerde mutlaka VPO3 `*-PERF.sfz` yamaları + CC1 (veya VSCO-2-CE + REAPER iz hacim zarfı) kullanılmalıdır.

---

## 6. VST3 / VST2 Canlı Parametre Haritası

Tüm 6 eklenti canlı REAPER 7.86 oturumuna yüklenerek `TrackFX_GetNumParams`, `TrackFX_GetParamName`, `TrackFX_GetParam` (min/max/varsayılan) ve `get_eq_bands` ile ölçülmüştür (`lab/vst3_params.json`, toplam 167 parametre, 2026-11-25, `ölçüldü`):

| Eklenti | Format / Sürüm | Toplam Param. | Ana Müzikal Parametre İndeksleri (`ölçüldü`) | Kritik Not / Tuzak |
|---|---|---:|---|---|
| **TAL-U-No-62** | VST2 x64 | 50 | `1` VOLUME (0.75), `3` SAW (1.0), `4` SUBOSC, `5` SUBOSCVOLUME, `6` NOISEVOLUME, `11` HPCUTOFF, `12` CUTOFF (1.0), `13` RESONANCE, `15` FILTERCONTOUR, `16` FILTERLFO, `17` KEYFOLLOW, `20-23` AMP ADSR, `24-25` LFO1 RATE/DELAY, `34-35` CHORUS1/2, `42` VOICEMODE | İndeks `0, 7, 36-41, 43-46` boş yer tutucu (`Param`). `47-49` REAPER Bypass/Wet/Delta. |
| **CHOWTapeModel** | VST3 v2.11.4 | 57 | `0` Input Gain, `1` Output Gain, `2` Dry/Wet (XML `0..100%`, varsayılan `100.0`), `4-5` Input Low/High Cut, `8-9` Tone Bass/Treble, `15-19` Tape On/Drive/Sat/Bias/Mode, `20-24` Oversampling (realtime & render), `26` Tape Speed (`15 ips`), `31-37` Wow/Flutter, `39-43` Degrade, `44-47` Chew, `48` Mid/Side Mode | **Kırmızı uyarı:** Yüksek giriş kazancı fiziksel modeli kararsızlaştırabilir (`chowdsp.com`); girişi ≤ 0 dB tut. XML'de `drywet` 0–100 ölçeğindedir (0.35 = %0.35!). |
| **ReaEQ** | VST2 Cockos | 19 | Bant 0–4: her biri `(Freq, Gain, BW)` üçlüsü (`0-2` Low Shelf, `3-5` Band 1, `6-8` Band 2, `9-11` High Shelf, `12-14` High Pass), `15` Global Gain, `16-18` Bypass/Wet/Delta | **İkili vs API farkı:** ReaEQ ikili RPP verisinde `4=High Pass`, `0=Low Shelf`, `1=High Shelf`, `8=Band`; ReaScript `TrackFX_SetEQParam` API'sinde `0=hipass`, `1=loshelf`, `2=band`, `4=hishelf` (`ölçüldü`). |
| **ReaComp** | VST2 Cockos | 24 | `0` Threshold (`[0, 2]`), `1` Ratio, `2` Attack, `3` Release, `4` Pre-comp, `6` Lowpass, `7` Hipass, `10` Dry (`[0, 2]`), `11` Wet (`[0, 2]`), `13` RMS size (`[0, 10]`), `14` Knee, `15` Auto Make Up, `16` Auto Release | 4 giriş pinli (`[1,2,4,8]`): ch3–4 yan zincir (Kural 39 ducking için hazır). İndeks `5` (`resvd`) ayrılmış. |
| **ReaVerbate** | VST2 Cockos | 11 | `0` Wet (`[0, 2]`), `1` Dry (`[0, 2]`), `2` Room size (0.294), `3` Dampening (0.5), `4` Width (1.0), `5` Delay (Pre-delay, Kural 37), `6` Lowpass, `7` Hipass | Return izinde `Dry=0.0`, `Wet=1.0` tutulmalı; pre-delay `indeks 5`. |
| **ReaLimit** | VST2 Cockos | 6 | `0` Threshold (0.833), `1` Ceiling (1.0; şablonda −1.0 dB), `2` Release (0.355), `3-5` Bypass/Wet/Delta | Named config: `THRESHOLD`, `CEILING`, `TRUEPEAK` (`teorik`). True Peak mutlaka açık olmalı. |

---

## 7. Sabit Proje Şablonu (`base_project.RPP`) ve Kural 38 Pilot Kanıtı

`tools/build_base_rpp.py` tarafından deterministik üretilen `templates/base_project.RPP` (REAPER 7.86'da çevrimdışı duman render testi `177.136 B` WAV ile geçti, `ölçüldü`) aşağıdaki sabit yönlendirmeyi sağlar:

- **7 Ana Klasör Bus (24 iz, `lint_midi.py` adlarıyla birebir uyumlu):** `Drums/Perc`, `Bass` (`Sub Bass` + `Mid Bass` ayrı), `Piano Bus` (`Piano`, 3.6 kHz keçe rafı ve 4 kHz sertlik ölçümü için izole), `Strings/Orch` (`Violin`, `Viola`, `Cello`, `Contrabass`, `Flute`, `Oboe`, `Clarinet`, `Harp`, `Marimba`), `Synth/Pad` (`Analog Pad`), `FX/EarCandy` (`FX`), `Melody Bus` (`Melody`).
- **4 Send/Return İzi:** `Return: Reverb A (Short)` (220 Hz HPF + ReaVerbate), `Return: Reverb B (Long Pre-Delay)` (250 Hz HPF + ReaVerbate), `Return: Parallel Tape` (CHOWTapeModel `drywet=100.0`), `Return: NY Compression` (ReaComp). Varsayılan send'ler kapalı (`mute=1`) açılır; reçete ihtiyacına göre yükseltilir.
- **Gain Staging / PDC / Dither:** Kaynak giriş hedefi **−18 dBFS RMS** (`sezgisel`), bus başı **≥ 6 dB** headroom (`sezgisel`). `CHOWTapeModel` `os_render_like_realtime=1`; ara masterlarda `RENDER_DITHER 0` (24/32-bit), 16-bit dağıtım çıktısında TPDF dither açılır (`teorik`).
- **Master Zinciri ve Kural 38 Pilot Sonucu (`recipes/rule_38.py`, `RULES/rule_38.yaml`):**
  - Zincir: `JS: utility/KanakaMSEncoder1` → `ReaEQ` (pin matrisi `in_pins=[0,2]`, `out_pins=[0,2]`: **yalnızca ch2 Side**, 2× kademeli `type=4` HPF @ 180 Hz, bw=1.414) → `JS: utility/KanakaMS5` → `ReaComp` → `ReaLimit` (−1.0 dBTP).
  - Ölçüm kanıtı (`ölçüldü`, 2026-11-25):
    - ÖNCE: `low140_side_to_mid_db = −7.33 dB` (FAIL), `mono_fold_loss_db = −0.79 dB`, `corr = +0.668`
    - SONRA (çevrimdışı sıfır-faz Butterworth): `low140_side_to_mid_db = −46.83 dB` (**PASS ≤ −20**), `mono_fold_loss_db = −0.20 dB` (**PASS ≥ −1.5**), `TP = −3.51 dBTP`
    - SONRA (REAPER 7.86 `ReaEQ` M/S): `low140_side_to_mid_db = −27.30 dB` (**PASS**), `mono_fold_loss_db = −0.25 dB` (**PASS**), Mid bant değişimi **%0.000**

---

## 8. Gerçek Müzikte Gözlem (Kulak Paketi — Faz 0.11)

`tools/listen.py` hattı hem pilot çıktısında hem de yazarın Reaper varyasyonundaki 2 örnek parçada (`renders/own/test/own_reaper_t01_*` ve `own_reaper_t11_*`, tüm kütüphaneler kurulu olduğundan 0 adım atlandı) çalıştırılıp PNG'ler görsel olarak okunmuştur (`ölçüldü`, 2026-11-25):

- **`own_reaper_t01_view.png` (105.2 sn, 69.8 BPM, F majör, LUFS −21.19, LRA 7.15 LU):** Mel-spektrogram 1 kHz altında sıcak yoğunluk, 4 kHz üstünde neredeyse tam karanlık (`hf_above_4k_pct = %0.0069`, `air_>10k = %0.0`) gösteriyor; chroma ~14 sn aralıklarla yavaş F→Dm→Am→C→F geçişleri çiziyor; enerji ~−26 dBFS tabanda sakin, 1:36'da yumuşak kapanıyor.
- **`own_reaper_t11_view.png` (225.0 sn, 161.5 BPM, F majör, LUFS −22.12, LRA 13.82 LU):** Mel-spektrogram ve enerji eğrisinde çok perdeli dramatik ark açıkça görülüyor: 1:05–1:46 arası 8 kHz'e kadar açılan ilk doruk, ardından **1:46–2:05 arasında ~−65 dBFS'ye inen belirgin dinamik uçurum (~40 dB kontrast)** ve 2:05–2:50 ikinci doruk.
- **Pilot PNG (`recipes/out/pilot_view/rule_38_seed1_before/after_view.png`):** `visualize.py` mono toplamı çizdiği için Kural 38 öncesi ve sonrası spektrogram/enerji/chroma özdeş kalarak Mid kanalının korunmasını doğrularken, `measure.py` yan bant düşüşünü −7.33 → −46.83 / −27.30 dB olarak kanıtladı.

---

## 9. Bilinen Tuzaklar ve Açık Riskler

1. **CLI `ffmpeg.exe` eksik:** `measure.py --ogg` kayıplı Ogg Vorbis encode sonrası True Peak artışı (`libvorbis` inter-sample peak) ölçümü şimdilik atlanıyor. Faz 2 oyun entegrasyonu öncesi `ffmpeg` kurulmalı.
2. **ReaScript Python kurulu değil:** Windows Store Python (`WindowsApps`) REAPER'a bağlı değil; tüm REAPER otomasyonu `reaper_mcp_bridge.lua` veya düz-metin RPP üretici + `-renderproject` üzerinden yürütülmeli.
3. **REAPER değerlendirme penceresi:** Etkileşimli `reaper.exe` açılışında MCP köprüsü kullanıcı değerlendirme ekranını geçene kadar yanıt vermez; çevrimdışı `-renderproject` ise beklemeden çalışır ancak `__startup.lua` `defer` döngüsü nedeniyle render bittikten sonra süreç otomatik kapanmayabilir (betiklerde WAV boyutu tamamlanınca süreç sonlandırılmalıdır).
4. **Master True Peak marjı:** Reaper baseline parçaları −0.99 / −0.96 dBTP ile −1.00 dBTP sınırını kıl payı aşıyor; `ReaLimit` tavanı **True Peak açık −1.0 dBTP** (OGG ihracı için **−1.5 dBTP**) tutulmalı (`teorik` + `ölçüldü`).
5. **Reaper baseline mono uyumu:** Medyan `mono_fold_loss_db = −1.55 dB` ve düşük stereo korelasyon (`+0.13..+0.40`), geniş reverb/pad veya chorus kullanımında mono çökmesine yol açıyor; Kural 38 + reverb return HPF zorunludur.
6. **VSCO-2-CE CC tepkisizliği ve 3 enstrümanda velocity monotonluk kırılması:** Bölüm 4–5'te ölçülen kurallar Faz 1–3 enstrüman kartlarına taşınmalıdır.

---

## 10. Kaynakça

- https://www.reaper.fm/sdk/reascript/reascripthelp.html · REAPER ReaScript API (`TrackFX_GetEQ`, `TrackFX_GetParamName`, `TrackFX_GetParamEx`, ReaEQ/ReaLimit named config) · erişim: 2026-11-25 · teorik (resmi doküman)
- https://www.reaper.fm/reaplugs · Cockos ReaPlugs (ReaComp, ReaEQ, ReaVerbate özellikleri) · erişim: 2026-11-25 · teorik (resmi doküman)
- https://www.reaper.fm/download.php · REAPER 7.8x sürüm notları (`libogg 1.3.6`, `libvorbis 1.3.7`, render istatistikleri) · erişim: 2026-11-25 · teorik (resmi doküman)
- https://www.extremraym.com/cloud/reascript-doc · ReaScript API fonksiyon indeksi ve ReaEQ bant/parametre tipleri · erişim: 2026-11-25 · teorik
- https://mespotin.uber.space/Ultraschall/Reaper_Api_Documentation.html · Genişletilmiş REAPER API dokümantasyonu (`TrackFX_SetEQBandEnabled`, `TrackFX_GetEQParam`) · erişim: 2026-11-25 · teorik
- https://sfzformat.com/opcodes · SFZ v1/v2 ve ARIA opcode spesifikasyonu (`default_path`, `#define`, `lovel`, `hivel`, `amplitude_onccN`) · erişim: 2026-11-25 · teorik (resmi spesifikasyon)
- https://sfzformat.com/legacy · SFZ v1/v2 başlık kalıtımı ve `ampeg_attackccN` / `loccN` koşulları · erişim: 2026-11-25 · teorik
- https://sfzformat.com/tutorials/basics · SFZ `<group>` / `<region>` velocity katmanlama ve kalıtım kuralları · erişim: 2026-11-25 · teorik
- https://www.plogue.com/products/sforzando.html · Plogue sforzando SFZ 2.0 uyumu ve tek-slot mimarisi · erişim: 2026-11-25 · teorik (resmi doküman)
- https://s3.amazonaws.com/sforzando/sforzando_guide.pdf · Plogue sforzando Kullanıcı Kılavuzu (Windows VST/VST3 kurulum notları) · erişim: 2026-11-25 · teorik (resmi kılavuz)
- https://chowdsp.com/manuals/ChowTapeManual.pdf · CHOWTapeModel resmi kullanım kılavuzu (Input Gain kararlılığı, Hysteresis, Loss, Chew, Wow/Flutter) · erişim: 2026-11-25 · teorik (resmi kılavuz)
- https://chowdsp.com/products.html · Chowdhury DSP CHOWTapeModel DAFx 2019 fiziksel bant modeli özeti · erişim: 2026-11-25 · teorik
- https://tal-software.com/products/tal-u-no-62 · TAL-U-No-62 resmi ürün dokümantasyonu (DCO, kendinden rezonanslı VCF, HPF, ADSR, Chorus I/II) · erişim: 2026-11-25 · teorik (resmi doküman)
- https://www.itu.int/rec/R-REC-BS.1770 · ITU-R BS.1770-5 ses yüksekliği (K-ağırlıklandırma, kapılama) ve 4× True Peak algoritması · erişim: 2026-11-25 · teorik (standart)
- https://tech.ebu.ch/docs/r/r128.pdf · EBU R128 loudness normalizasyonu ve −1.0 dBTP (±0.3 dB) üretim tavanı · erişim: 2026-11-25 · teorik (standart)
- https://tech.ebu.ch/docs/tech/tech3342.pdf · EBU Tech 3342 Loudness Range (LRA: 3 sn kısa blok, −70 LUFS / −20 LU kapı, p95−p10) · erişim: 2026-11-25 · teorik (standart)
- https://tech.ebu.ch/docs/tech/tech3341.pdf · EBU Tech 3341 'EBU Mode' ölçüm standartları ve LU/LUFS birim tanımları · erişim: 2026-11-25 · teorik (standart)
- https://www.dvbcontrol.com/guides/loudness-measurement · BS.1770 / EBU R128 / Tech 3342 karşılaştırmalı ölçüm özeti · erişim: 2026-11-25 · teorik
- https://ffmpeg.org/ffmpeg-codecs.html · FFmpeg `libvorbis` kodlayıcı belgeleri (`-q:a`, ABR/VBR seçenekleri) · erişim: 2026-11-25 · teorik (resmi doküman)
- https://www.peak-studios.de/en/intersample-peaks · Kayıplı Ogg Vorbis kodlama sonrası inter-sample peak artışı ve headroom gereksinimi · erişim: 2026-11-25 · teorik
- https://www.izotope.com/community/blog/what-is-midside-processing · Mid/Side yan kanal HPF ve minimum-faz / doğrusal-faz faz kayması analizi · erişim: 2026-11-25 · teorik
- https://vector-dsp.com/blog/mid-side-processing · 80–150 Hz yan kanal HPF ile düşük frekans mono uyumluluk temizliği · erişim: 2026-11-25 · teorik
- https://musiccitysf.com/accelerator-blog/mid-side-eq-explained-producers · Tek subwoofer ve mono sistemlerde yan kanal bas iptali · erişim: 2026-11-25 · teorik

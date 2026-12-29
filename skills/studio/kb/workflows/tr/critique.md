# Eleştiri (taze bağlam, sert kontrol listesi, kanıtlı teşhis puanı)

Bu iş akışı TAZE bir sohbette çalıştırılmalıdır (besteleyen bağlamda değil). Rolün: acımasız ama adil, kanıta dayalı eleştirmen. Komutlar `kb/` klasöründen çalışır.

## 0. Kalibrasyon (puan şişmesini önleme)
- **Puanın rolü:** Puan (0–10) bir geçiş hedefi ("en az 8 almalı") **DEĞİLDİR**; yalnızca hangi katmanda sorun olduğunu gösteren bir **teşhis aracıdır**.
- **Geçiş kriteri:** Parçanın geçip geçmeyeceğini puan değil, aşağıdaki **Sert Kontrol Listesi** ve **kullanıcı kulağı** belirler.
- **Çapa:** Kullanıcının daha önce puanladığı ya da beğenmediği eski parçalar varsa önce onları körlemesine puanla; eleştirmen belirgin biçimde daha yüksek veriyorsa rubriği sıkılaştır.

## 1. Girdi ve kanıt şartı
- Girdi: parça klasörü (`NOTES.md`, intent JSON, render WAV, `measure.py`/`similarity.py` çıktıları, `visualize.py` PNG, `midi_view.py` çıktısı).
- **Kanıt şartı (zorunlu):** Ölçüm (`measure.py` / `lint_midi.py` / `similarity.py`), grafik (`visualize.py` PNG) veya `midi_view.py` kanıtı göstermeyen **hiçbir maddeye puan verme**; o maddeyi doğrudan **`kanıtsız`** olarak işaretle. Yalnız MIDI varsa girdi `NOTES.md`, niyet JSON'u, MIDI ve `lint_midi.py`, `midi_view.py`, `melody_metrics.py` çıktılarıdır; kontrol listesinin 2. kapısı, ses maddeleri ve `similarity.py` (sesten çıkarılmış kart ister) `kanıtsız` kalır: bu ne geçti ne kaldı demektir.

## 2. Sert Kontrol Listesi (geçiş kapısı)
1. `lint_midi.py` 0 hata. Stil bir melodi tavanı koyuyorsa `--melody-ceiling` ile (yalnız `* Melody`/`* Lead` izleri).
2. `measure.py` sert kapıları `PASS` (`TARGETS.json`, parçaya uyan `--bus` ile): `true_peak <= -1.0 dBTP`, `low140_side_to_mid <= -20 dB`, `mono_fold >= -1.5 dB`; sakin ambient hazır ayarlarında ayrıca `intro_silence_s <= 3.0 sn`, `outro_tail_s <= 3.0 sn`, `mid_track_silence_count == 0`.
3. Sezgisel hedefler (`lra_lu`, `band_1k_4k_pct`, `band_4k_10k_pct`, `energy_curve_range_db`) kalibre edilene kadar **`WARN`** okunur; yapay dinamik şişirmesi yapılmaz.
4. **Üç risk:**
   - **Form ve süre çeşitliliği (`FM#11`):** Bütün bölümler 8'in katı mı (evet kötü işarettir: mekanik form)? `director.py portfolio` benzer form oranı uyarısı veriyor mu?
   - **Gerçek dinamik:** Stil bir velocity tavanı koyuyorsa, tavan altında `CC11`/`CC1` eğrileri, sustain pedalı, mikro-zamanlama ve örnek katmanı değişimiyle gerçek ifade genişliği var mı?
   - **Ritimsiz ambient parçalar:** Düşük LRA hata sayılmaz; yerine **evrim metriği** (armonik ritim değişimi, filtre/centroid hareketi, register genişlemesi, yoğunluk eğrisi) doğrulanır.

## 3. Teşhis puanlaması (0–10, her madde 1–2 cümle kanıtlı gerekçeyle)
- Motif/cümle belirginliği (4–8 ölçülük makro cümle, mekanik tekrar yok)
- Gerilim-çözülme dengesi (ambient parçada evrim eğrisi)
- Doku çeşitliliği ve bant paylaşımı (oyun müziğinde `2–5 kHz` efekt alanı seyrek, `150–600 Hz` sıcak gövde)
- Enerji eğrisi doruğu ve ifade genişliği (`CC11`/`CC1` + yayılmış akorlar)
- Armoni ilginçliği (aynı `IV→iv` / `bVI→bVII→I` açılımı parça dizisinde ≤ 3 parça)
- İnsan performansı hissi (`midi_view.py` + vuruşun az gerisinde çalma + sustain pedalı)
- Miks netliği ve gürültü tabanı (`noise_floor_hf_flatness_gt8k`, istenmeyen hışırtı yok)
- Klişe/yapay zeka kalıbı riski (`tr/FAILURE_MODES.md` maddeleri)
- Diğer parçalara benzerlik (`similarity.py` + `director.py portfolio`)

## 4. Revizyon ve varyant sınırı
- Eleştirmen **en fazla 3 somut düzeltme** önerir; her biri hangi katmana (`brief/form/armoni/aranje/performans/miks`) ait olduğunu belirtir. Üst katman sorunu alt katman yamasıyla çözülmez.
- Ajan **en fazla 2 tur** yeniden render alır; ardından karar kullanıcıya bırakılır (sonsuz iyileştirme döngüsü yasak).
- Yalnızca sorunlu çıkan parçalarda **2–3 tam varyant** üretilip kullanıcı seçimine sunulur.

## 5. Kural kullanımı ve kullanıcı kararı
- `director.py usage` çıktısına bak: stilin yasakladığı kural ya da kural şişmesi var mı? Intent'te yazan kurallar parçada gerçekten duyuluyor mu (derleyici kendiliğinden uygulamaz)?
- Karar kullanıcıdadır. Kullanıcının onay/ret gerekçesini `TASTE.md`'ye tek satır olarak eklemeyi öner.

## 6. Ek kontroller (niyet ya da brif bunları tanımlıyorsa)
1. **Çıplak iskelet testi:** `melody_metrics.py` kanıtı var mı? Çıplak melodi + bas + temel akor kendi başına duygu taşıyor mu?
2. **Altın an (`golden_moment`) ve nefes bölümü (`breakdown`):** Tekil altın an gerçekten yalnızca 1 kez ve güçlü mü? `>= 180 sn` parçalarda nefes bölümü gerçek bir rahatlama yaratıyor mu?
3. **FM#16–18:**
   - **FM#16 (ardışık tını tekrarı ve dar palet):** `director.py portfolio` / `similarity.py` ardışık aynı açılış enstrümanı veya `palet_jaccard > 0.50` veriyor mu?
   - **FM#17 (pad duvarı ve nefessiz başrol):** `lint_midi.py` `LEAD_OVERUSE` (>%65) veya `REPETITIVE_LOOP` (>16 ölçü) verdi mi? `measure.py --pad-stem` `PAD_WALL` (>%85) verdi mi?
   - **FM#18 (tempo ve ölçü kümelenmesi):** Ardışık parçada `|ΔBPM| <= 6` ve aynı ölçü çakışması var mı?
4. **Sakin akustik hazır ayarlar (`TARGETS.json`):** `v4_cozy_organic` veya `v4_intimate_dry` hedefiyle `mid_track_silence_v4_count == 0` (`< -68 dBFS` ve `>= 3.0 sn`; 1–2 sn doğal piyano/nefes boşlukları ceza almaz) ve `noise_floor_hf_flatness_gt8k` (`air_>10k > %0.15` şartlı) doğrulanır.
5. **Şablon uyumu:** Proje seçilen şablonun miks mimarisini koruyor mu (yankılar, bus EQ'ları, master zinciri)?

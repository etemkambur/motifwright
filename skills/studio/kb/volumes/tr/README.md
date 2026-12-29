# Ciltler — zorunlu bölümler (ajanın yazacağı bilgi bankası)

Sekiz cilt yalnız Türkçedir. `C:\SoundBanks\...` ve `C:\Program Files\...` yolları yazarın kurulumundan örnektir; kendi yollarınla değiştir. Ölçüm tabloları yazarın bilgisayarına, kütüphanelerine ve parçalarına aittir; adı geçen bazı dosyalar (`lab/baseline.json`, `renders/own/`) yayımlanmadı.

Dosya adı: `volumes/CILT_0N_<ad>.md`. Her cilt kısa-ve-yoğun olmalı (hedef 400-900 satır); ayrıntılı kod `recipes/`'e gider. Her sayı güvenilirlik etiketi taşır. Sanatçı/parça adı yok.

| Cilt | Dosya | Faz | Zorunlu bölümler |
|---|---|---|---|
| 1 | `CILT_01_armoni_motif.md` | 1 | Armonik sözlük (modal renkler, medyant, sus/add, kromatik) · Voice-leading kuralları ve paralel/ters yön ölçütleri · **Motif DNA kaydı** (ritim iskeleti, aralık profili, kontur; JSON şeması; `motifs/` kütüphanesi) · Dönüşüm operatörleri (inversion, retrograde, augmentation, diminution, sequence, fragmentation) ve Python reçeteleri · Pedal/reharmonization |
| 2 | `CILT_02_aranje_ritim.md` | 1 | Ritim matematiği (grid, swing, poliritim periyotları, hemiola, metrik kırılma) · Form kırılma teknikleri ve gerilim eğrisi şablonları · Katman ekle/çıkar stratejileri · Kural ↔ bölüm eşlemesi |
| 3 | `CILT_03_analog_ses.md` | 2 | Analog sentez reçeteleri (TAL-U-No-62 parametre haritası) · Bant doygunluğu/wow-flutter (CHOWTapeModel) · Zarf/atak tasarımı · Hibrit tını (organik+sentetik) · Timbral morphing otomasyon |
| 4 | `CILT_04_miks_mastering.md` | 2 | Psikoakustik (maskeleme, Fletcher-Munson, missing fundamental) · Gain staging ve bus yapısı · Mid/Side, mono uyumu · Reverb derinliği, pre-delay, ducking · Mastering hedef zinciri · **Oyun entegrasyonu ve loop** (wrap-around kuyruk, loop noktası, stem/katman export, OGG sonrası true peak, Unity adaptif katmanlar, mobil hoparlör) |
| 5 | `CILT_05_orkestrasyon_performans.md` | 3 | Enstrüman aralıkları ve yazım kuralları · Yaylı/nefesli artikülasyon ve CC1/CC11 nefes eğrileri · Rubato/tempo haritası yazımı (REAPER) · El mikro-zamanlaması · Hayalet vuruş/velocity şekillendirme · Lab ölçümlerinden telafi tabloları |
| 6 | `CILT_06_donanim_haritasi.md` | 0 | Ortam kaydı (iki Python) · SFZ banka haritası (aralık, katman, eksik örnek) · Velocity→dB tablosu · Atak gecikmesi (ms) · CC1/CC11 yanıtı · VST3 parametre haritası · base RPP sinyal zinciri · Bilinen tuzaklar |
| 7 | `CILT_07_melodi_form.md` | 1 | Melodi konturu, aralık dağılımı, cümle yapıları (4+4, 3+3+2, soru-cevap) · Tekrar/varyasyon oranı · Beklenti-sürpriz · Ölçülebilir melodi metrikleri (kontur eğrisi, aralık histogramı, tekrar oranı) · Form şablonları (2.5-4.5 dk lineer, loop) |
| 8 | `CILT_08_stil_cesitlilik.md` | 3 | Stil profili şeması ve nasıl türetilir (`styles/`) · Referans kartından stil çıkarma · Çeşitlilik/benzerlik denetimi · Portföy kotaları · FAILURE_MODES dedektörleri · Eleştirmen rubriği |

## Cilt yazım protokolü
1. Cilt iskeletini önce başlıklarla diske yaz.
2. Bölüm bölüm doldur; her bölüm bitince kaydet.
3. Her tekniğin yanında: formül/sayı (+etiket), kısa neden, çalışan reçete bağlantısı (`recipes/…`), "ne zaman yanlış olur".
4. Her ciltte **Kaynakça** bölümü zorunlu, ≥ 5 benzersiz URL (`RESEARCH_PROTOCOL.md` kotaları), ve "gerçek müzikte gözlem" bölümü (kulak paketinden).
5. `<!-- DOLDUR` kalıntısı bırakma (denetleyen betik bu sürümde yok; elle bak).

Ciltlerde adı geçip burada olmayan ölçüm dosyaları (`lab/*.json`, `renders/own/`, `verify_phase.py`) yayımlanmadı.

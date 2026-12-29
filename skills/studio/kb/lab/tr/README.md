# Lab (Faz 0) — ajanın "kulağını" ölçümle kurma

Çıktılar bu klasöre yazılır; hepsi `guvenilirlik: ölçüldü` taşır ve Cilt 6'ya özetlenir.

Bu depoda yalnız `velocity_table*.json` ve `cc_response*.json` var; yazarın bilgisayarında ölçüldüler. Kendi kütüphanelerinle yeniden ölç. Aşağıdaki diğer dosyalar yayımlanmadı.

| Dosya | Üreten | İçerik |
|---|---|---|
| `baseline.json` | `tools/measure.py --baseline <parça klasörü> --out lab/baseline.json` | Referans parçaların LUFS/LRA/true peak/crest/stereo/mono/bant p10-p90 aralığı |
| `sfz_sso.json`, `sfz_vpo3.json`, `sfz_vsco2ce.json` | `tools/lab_scan_sfz.py C:\SoundBanks\<banka> --out ...` | bölge sayısı, tuş aralığı, velocity katmanları, **eksik örnekler**, ampeg_attack |
| `notes/` | REAPER render (ajan yazar) | `<enstruman>_v<vel>.wav` tek nota render'ları (velocity 16…127 adım adım) |
| `velocity_table.json` | `tools/lab_analyze_notes.py lab/notes --out lab/velocity_table.json` | velocity→dB, dinamik aralık, monotonluk, **onset (atak gecikmesi) ms** |
| `cc_response.json` | ajan ölçer | CC1/CC11 değerlerine karşı seviye (dB) ve parlaklık (spektral centroid) eğrisi |
| `vst3_params.json` | ajan çıkarır | TAL-U-No-62, CHOWTapeModel, ReaPlugs parametre adı/aralık/varsayılan |

## Render nasıl alınır (ajan çözer, kısıt: kullanıcı makinesi)
Seçenek A (önerilen): ReaScript Python ile geçici proje oluştur → Sforzando'ya SFZ yükle → tek nota MIDI ekle → `reaper.exe -renderproject`/Render API ile WAV al. Seçenek B: kullanıcı REAPER'da elle batch render alır, ajan ölçer. Ajan hangi seçeneğin çalıştığını kullanıcıya söyler; çalıştıramadığını tahminle doldurmaz.

## Uyarı
Ölçülen onset gecikmesi bir eşik (varsayılan −40 dBFS) yöntemidir; Kural 30'un "atak telafisi" için kullanılır. Eşiği ve yöntemi Cilt 6'ya yazın.

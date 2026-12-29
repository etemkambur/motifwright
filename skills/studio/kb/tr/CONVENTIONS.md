# Konvansiyonlar

## Güvenilirlik etiketi (her sayı için zorunlu)
| Etiket | Anlamı | Nasıl yükselir |
|---|---|---|
| `sezgisel` | Başlangıç aralığı, deneyime dayalı tahmin | Lab/render ölçümü → `ölçüldü` |
| `teorik` | Akustik/müzik teorisinden türetilmiş (formül gösterilir) | Ölçümle doğrulanırsa `ölçüldü` |
| `ölçüldü` | Yazarın bilgisayarında, o örnek bankası/plugin ile ölçüldü (araç ve tarih belirtilir) | — |

Ajan sayıyı kullanırken etiketini söyler. Etiketsiz sayı yazılmaz.

## Sıfır taklit politikası
Bilgi bankasında, kodda, commit mesajında, intent/NOTES dosyalarında sanatçı/grup/parça/yapımcı/oyun adı geçmez. Referanslar yalnızca `analyze_reference.py` kartı olarak girer.

## Dosya konvansiyonları
- UTF-8, `pathlib`, LF satır sonu.
- Cilt dosyaları: `volumes/CILT_0N_<ad>.md`. Her cilt `volumes/README.md`'deki zorunlu bölümleri içerir.
- Kural kartı: `RULES/rule_NN.yaml`. Durum akışı: `iskelet` → `taslak` → `test_edildi` → `onaylandi`.
- Reçeteler: `recipes/rule_NN.py` — tek başına çalışır (`python recipes/rule_NN.py --seed 1`), `recipes/out/` altına küçük bir demo MIDI/RPP yazar, MIDI ise `lint_midi.py`'dan geçer. Karttaki `c_reaper_recete` bölümü bu kodun özeti + REAPER/plugin parametreleridir.
- Rastgelelik: her zaman `random.Random(seed)`. Global `random` yasak.
- Parça klasörü: `renders/<parca_id>/` → `NOTES.md`, intent kopyası, MIDI, WAV, `*_card.json`, `*_view.png`.

`research_notes/` kısa ham araştırma notlarıdır (kendi cümlelerinle, kaynak URL'li); araştırmayı tekrarlamamak için önbellektir.

## Kart doluluğu tanımı
Bir kart `taslak` olabilmek için: 6 bölümün (a_etki, b_teori, c_reaper_recete, d_yasak, e_kaynaklar, f_gorsel_kanit) hepsi dolu, ≥ 3 benzersiz URL, `loop_modu` belirli, parametrelerin güvenilirliği işlenmiş, reçete dosyası mevcut. `test_edildi` için kabul testi bir demo çıktıda çalıştırılmış ve sonuç karta yazılmış olmalı. `onaylandi` için kullanıcı dinlemiş olmalı.

# Besteleme (brief → niyet → eskiz → onay → tam parça)

Girdi: kullanıcının brief'i (duygu, kullanım/mod, süre, varsa stil) ve çıktı klasörü. Brief eksikse TEK soru sor. Klasör söylenmezse çıktı `renders/<parca_id>/` olur. Bütün komutlar `kb/` klasöründen çalışır; Windows'ta `python` yoksa `py -3` kullan.

## 1. Hazırlık
- `styles/` altından uygun stil profilini seç (yoksa `styles/_TEMPLATE.yaml`'dan yeni türet).
- `TASTE.md` ve `tr/FAILURE_MODES.md` oku.
- `tr/CONSTRAINTS.md`'den seed ile bir kısıtlama kartı çek.

## 2. Niyet dosyası
`intents/_TEMPLATE.json` dosyasını `intents/<parca_id>.json` olarak kopyala ve doldur: gerilim eğrisi, form, armoni planı, motif(ler), kadro. Henüz kural seçme.

| Alan | Anlamı |
|---|---|
| `parca_id` | parça kimliği (dosya adıyla aynı) |
| `mod` | `oyun` (loop) / `album` (lineer) / `genel` |
| `seed` | tamsayı; aynı seed aynı MIDI'yi verir |
| `brief` | duygu, kullanım, süre (saniye) |
| `global` | `tempo_bpm`, `olcu`, `tonalite` (ör. `C minor`), `loop` (`gerekli`, `dikis_plani`), `kisitlama_karti` |
| `gerilim_egrisi` | bölümler: `bolum`, `olcu_baslangic`, `olcu_bitis`, `gerilim` (0-10) |
| `motifler` | `ritim_iskeleti` (vuruş), `aralik_profili` (yarım ses), `operatorler` |
| `armoni_plani` | bölüm başına `akorlar` |
| `kadro` | `iz`, `enstruman`, `rol` (`melodi`, `bas`, `armoni`) |
| `kurallar` | `kural` (numara), `rol` (`birincil` / `ikincil`), `bolumler`, `kapsam` (`ikisi` / `lineer`), `gerekce`, `parca_ozel` |

Derleyici tam üç iz üretir: melodi, akor (`rol: armoni`; yoksa `Strings`) ve bas. Kadrodaki diğer girdiler MIDI'ye geçmez. Tanımadığı akor niteliğini sessizce majör sayar; `midi_view.py` çıktısından denetle. Tek motifi küçük değişikliklerle yineler ve akorları MIDI 57-84 arasında tutar, yani alçak yaylı yazamaz: çıkan şey eskizdir, bitmiş tema değildir. Tema, karşı ezgi ve öteki izler 6. adımda yazılır.

## 3. Kural seçimi
`RULES/tr/INDEX.md` oku; 4-6 birincil kural + 1 parçaya özel kural (`parca_ozel: true`) seç; yalnızca onların kartlarını (`RULES/rule_NN.yaml`) aç. Niyet dosyasına gerekçeleriyle yaz. `RULES/tr/CONFLICTS.md` çakışmalarını denetle.

**Derleyici kuralları kendiliğinden uygulamaz.** Seçilen kurallar denetlenir ve kaydedilir; çıktıda `kanca_bekleyen` listesinde görünür. Her kuralın kartındaki reçeteyi sen uygularsın: armoni planını, motifi, gerilim eğrisini, MIDI'yi ya da REAPER projesini değiştirerek. Uygulayamadığın kuralı kullanıcıya söyle.

## 4. Doğrulama
```bash
python tools/director.py validate intents/<parca_id>.json
python tools/director.py portfolio
```
Hatasız geçene kadar düzelt. `portfolio` diğer parçalarla çeşitliliği denetler; ilk parçada karşılaştıracak bir şey yoktur (en az 2 niyet dosyası ister).

## 5. Eskizler ve onay kapısı
3-5 kısa eskiz üret (kısa gerilim eğrili niyet kopyaları), her birini lint'ten geçir. Eskizler motifte, armoni planında ya da gerilim eğrisinde ayrışsın: yalnız `--seed` değiştirmek sadece nota şiddetini değiştirir, perdeler ve ritim aynı kalır.
```bash
python tools/intent_to_midi.py intents/<parca_id>.json --out renders/<parca_id>/sketch_1.mid
python tools/lint_midi.py renders/<parca_id>/sketch_1.mid --key "C minor"
```
`--key` değerine parçanın tonalitesini yaz. DUR. Kullanıcıya eskizleri sun, seçim iste. Seçimi/redleri gerekçesiyle `TASTE.md`'ye ekle. Kullanıcı açıkça eskiz istemediğini söylerse kapı tam parçanın ilk hâline taşınır; kapı kalkmaz.

## 6. Tam parça
```bash
python tools/intent_to_midi.py intents/<parca_id>.json --out renders/<parca_id>/<parca_id>.mid
python tools/lint_midi.py renders/<parca_id>/<parca_id>.mid --key "C minor"
python tools/midi_view.py renders/<parca_id>/<parca_id>.mid
python tools/melody_metrics.py renders/<parca_id>/<parca_id>.mid
python tools/humanize.py renders/<parca_id>/<parca_id>.mid --out renders/<parca_id>/<parca_id>_h.mid --seed 1001 --no-attack-comp
python tools/lint_midi.py renders/<parca_id>/<parca_id>_h.mid --key "C minor" --stage humanized
```
`midi_view.py` çıktısını okuyup kendi MIDI'ni gözden geçir. Armoni yoğunlaşmadan önce melodi + bas + temel akor iskeletinin tek başına duygu taşıdığını kontrol et. Lint, `Melody`/`Lead` izlerine varsayılan olarak MIDI 79'a (G5) kadar izin verir; stil ya da parça başka tavan istiyorsa `--melody-ceiling` ver (0 = kapalı). Tavan ve başrol denetimi yalnız adında `Melody` ya da `Lead` geçen izleri görür; ana ezginin izine böyle ad ver.

**Asıl temayı yaz.** Derlenen dosya iskelettir. Şekli olan bir tema, karşı ezgi, alçak yaylı, eşlik kalıbı ya da üçten fazla iz için notaları `renders/<parca_id>/<parca_id>_nota.json` dosyasına sen yaz; niyete (aynı ton, bölümler, armoni, gerilim) ve kural kartlarındaki reçetelere uy:
```json
{"tempo": 84, "olcu": "3/4", "izler": [
  {"ad": "Piano Melody", "velocity": 60, "notalar": "A4:1 D5:2 | C5:1.5 Bb4:.5 A4:1 | v=70 G4:2 -:1"},
  {"ad": "Strings", "velocity": 42, "notalar": "D4+F4+A4:3 | % | ~:3", "ifade": [[1, 50], [3, 90]]}]}
```
```bash
python tools/nota_yaz.py renders/<parca_id>/<parca_id>_nota.json --out renders/<parca_id>/<parca_id>_v2.mid
```
`python tools/nota_yaz.py --help` yazımı anlatır (`-` sus, `~` uzat, `%` ölçüyü yinele, `+` akor, `@80` velocity, `pedal`); `intents/_ORNEK_NOTA.json` 60 saniyelik tam bir örnektir. Süresi tutmayan ölçüde durur ve ölçüyü söyler. Parça başına tek tempo ve tek ölçü vardır. Sonra `_v2` dosyasını lint, `midi_view.py`, `melody_metrics.py` ve `humanize.py`'den geçir: teslim edilecek dosya budur, derlenen dosya karşılaştırma için iskelet olarak kalır. `lint_midi.py ... --clash` ezgi ile öteki izler arasındaki yarım ses çatışmalarını listeler; istenen gerilimi hatadan ayıramaz ve armoni planına bakmaz, güçlü vuruşları sen de karşılaştır.

**İnsanlaştırma.** `humanize.py` varsayılan olarak yaylıları ve bazı çalgıları öne çeker; bu, yazarın ses kütüphanelerindeki yavaş atağı telafi eder (yaylılarda yaklaşık 130 ms). `--no-attack-comp` bunu kapatır: MIDI teslim ederken ya da başka seslerle çalışırken kullan. Döngüde her zaman `--loop-safe` ekle.

## 7. Şablon ve render (REAPER isteğe bağlı)
REAPER yoksa iş burada biter: teslim edilen MIDI'dir; bunu söyle. REAPER varsa şablon seç: `templates/base_project.RPP` (ReaPlugs + CHOWTapeModel; az eklenti) ya da `templates/base_project_v4.RPP` (sıcak/akustik; Dragonfly, TDR, ValhallaSupermassive de ister). Şablonun kopyasını `renders/<parca_id>/` altına koy. MIDI'yi projeye yerleştiren araç yoktur: REAPER'ı yönetebiliyorsan sen içe aktar ve enstrümanları yükle, yoksa kullanıcıdan iste. Render sonrası:
```bash
python tools/listen.py renders/<parca_id>/<parca_id>.wav --bpm 92 --out renders/<parca_id>/
python tools/similarity.py renders/a/a_card.json renders/b/b_card.json
```
Ölçümü, kartı ve PNG'yi oku (PNG'yi görsel olarak). Benzerlik denetimine karşılaştırılacak kart dosyalarını tek tek ver.

## 8. Teslim
Parça klasörüne `NOTES.md` yaz: hangi kurallar (hangisi gerçekten uygulandı), seed, parametreler, ölçüm sonuçları, kalan riskler. Sonucu `workflows/tr/critique.md` için hazır bırak. Müzikal kararı kullanıcının kulağı verir.

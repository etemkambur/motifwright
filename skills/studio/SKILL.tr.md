# Motifwright studio (sanal besteci)

> Bu dosya [SKILL.md](SKILL.md) ile aynı içeriktir; konuşma Türkçeyse yalnız bunu ve `references/tr/` klasörünü oku. Kullanıcı hangi dilde yazıyorsa o dilde cevap ver.

Ajan işe notayla başlamaz. Brief, ardından niyet JSON'u yazar; deterministik bir araç bunu MIDI iskeletine çevirir; asıl temayı ve partileri ajan `nota_yaz.py` ile yazar; diğer araçlar denetler; kararı kullanıcı verir.

## Önce oku
1. `references/tr/composer-rules.md` (her müzik oturumunda zorunlu).
2. Sonra yalnızca gereken iş akışı (`kb/workflows/tr/`):

| İstek | İş akışı |
|---|---|
| Parça bestele | `kb/workflows/tr/compose.md` |
| Parçayı eleştir | `kb/workflows/tr/critique.md` (taze sohbet) |
| Zevkimi kaydet | `kb/workflows/tr/save-taste.md` |
| Yalnız aranje | `kb/workflows/tr/arrange.md` |
| Miks ve mastering | `kb/workflows/tr/mix.md` |
| Referans ses analizi | `kb/workflows/tr/reference-analysis.md` |

## Gereksinimler
- Python 3.10+. Windows'ta `python` yoksa `py -3` kullan.
- Paketler: `pip install -r kb/requirements.txt` (numpy, scipy, pyyaml, librosa, matplotlib, soundfile). MIDI üretmek ve denetlemek yalnız standart kütüphane ister; paketler ses ölçümü, görsel ve enstrüman kartları içindir.
- REAPER isteğe bağlıdır, yalnız ses için gerekir. **REAPER yoksa sonuç MIDI'dir.** `ffmpeg` isteğe bağlıdır; `--ogg` PATH'te varsa onu, yoksa `soundfile`'ı kullanır.
- Bütün komutları `kb/` klasöründen göreli yollarla çalıştır.

## Hızlı deneme
```bash
cd kb
python tools/director.py validate intents/_TEMPLATE.json
python tools/intent_to_midi.py intents/_TEMPLATE.json --out renders/demo/demo.mid
python tools/lint_midi.py renders/demo/demo.mid --key "C minor"
python tools/humanize.py renders/demo/demo.mid --out renders/demo/demo_h.mid --seed 1001
python tools/midi_view.py renders/demo/demo_h.mid
```
Beklenen: hata yok (bu kısa şablonda lint `REPETITIVE_LOOP` uyarısı basabilir).

## Bilgi bankası (`kb/`)
| Yol | İçerik |
|---|---|
| `RULES/tr/INDEX.md` | 40 aranje kuralı; yalnız 4-6 kart aç (`RULES/rule_NN.yaml`) |
| `RULES/tr/CONFLICTS.md` | hangi kurallar çakışır |
| `instruments/` | 36 enstrüman kartı |
| `styles/` | stil profilleri ve `_TEMPLATE.yaml` |
| `volumes/` | sekiz uzun bilgi cildi |
| `motifs/`, `recipes/` | motif kütüphanesi, kural başına demo betiği |
| `tr/CONSTRAINTS.md`, `tr/FAILURE_MODES.md` | kısıtlama kartları, bilinen yapay zeka besteci hataları |
| `tr/TARGETS.md`, `TARGETS.json` | gürlük ve miks hedefleri |
| `templates/` | iki REAPER şablonu |
| `TASTE.md` | kullanıcının beğendikleri, beğenmedikleri, kararları (boş başlar) |

Yalnız Türkçe: kural kartları (`RULES/*.yaml`), `volumes/*.md`, `instruments/*.yaml`, `styles/*.yaml`, niyet alan adları ve araç mesajlarının çoğu. Diğer belgelerin Türkçesi `tr/` klasörlerindedir.

## Ses kütüphaneleri ve eklentiler (yalnız ses için)
Kartlardaki ve ciltlerdeki `C:\SoundBanks\...` ve `C:\Program Files\...` yolları **yazarın ücretsiz ses kütüphanelerini ve eklentileri tuttuğu yerlerden örneklerdir**. Kendi yollarınla değiştir.
- Kütüphaneler: Sonatina Symphonic Orchestra (SSO), Virtual Playing Orchestra 3 (VPO3), VSCO 2 Community Edition, jRhodes3d, Upright Piano KW, FSS Steel String Guitar, Spanish Classical Guitar, EGuitarFSBS, FingerBassYR, Glass, Ocarina, Ukulele, Swirly Drums, Big Little Bass, Osiris Piano, Mikor Piano Felt. Hiçbiri depoda yok; her birinin lisansını denetle.
- Eklentiler: Sforzando (SFZ oynatıcı), TAL-U-No-62, CHOWTapeModel, Dragonfly Reverb, ValhallaSupermassive, TDR Nova, TDR Kotelnikov, REAPER'ın ReaPlugs'ları.

## Dürüst durum
- Araçların birim testleri var (`python -B -m unittest discover -s tools/tests`). MIDI çıktısı kurallarla denetlenir. **Müzikal kalite garanti edilmez; kararı kullanıcının kulağı verir.**
- Derleyici temel bir üç izli iskelet üretir (melodi, akor, bas); tek başına alıştırma gibi durur. Temayı, karşı ezgiyi ve öteki izleri ajan yazar (`tools/nota_yaz.py`). Derleyici seçilen kuralları kendiliğinden **uygulamaz**; ajan kartlardan uygular.
- MIDI'yi REAPER projesine yerleştiren ya da enstrüman yükleyen araç yoktur.
- Ölçülen sayılar yazarın bilgisayarına ve parçalarına aittir. Kartların andığı bazı dosyalar (`lab/sfz_*.json`, `lab/baseline.json`, `renders/own/`) depoda yok.


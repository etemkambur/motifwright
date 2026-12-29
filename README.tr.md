# Motifwright — yapay zekâ araçları için besteci

[English](README.md) · **Türkçe**

Yapay zekânın notaları tahmin etmek yerine adım adım ve kontrollü biçimde, **MIDI** olarak enstrümantal müzik yazmasını sağlayan skill'ler ve araçlar: kısa tarif → niyet dosyası → MIDI → kural kontrolü → insan hissi → eleştiri.

> **Erken sürüm.** Araçlar çalışıyor ve sınandı ama kâğıt üstünde doğru nota, dokunan müzik demek değil. Bitmiş parça değil, geliştireceğin eskizler bekle. Son sözü kulağın söyler.

## Dinle
<img src="images/from-8-bit-to-orchestra.jpg" width="360" alt="From 8-Bit to Orchestra">

**"8-bit'ten Orkestraya"**: tek parça, dört ses. Parçayı bu depodaki araçlarla bir yapay zekâ yazdı. Dört kayıt da aynı 788 notayı aynı ses yüksekliğinde çalıyor; değişen yalnız ses.

| | Ses | Dinle |
|---|---|---|
| 1 | **Sade Python**: kodla hesaplanan 8-bit tarzı dalgalar | [▶ 0:48](https://etemkambur.github.io/motifwright/demo/1_python.mp3) |
| 2 | **SuperCollider**: sentezleyici orkestrası | [▶ 0:50](https://etemkambur.github.io/motifwright/demo/2_supercollider.mp3) |
| 3 | **MuseScore Studio**: programın kendi enstrümanları | [▶ 0:52](https://etemkambur.github.io/motifwright/demo/3_musescore.mp3) |
| 4 | **REAPER**: gerçek enstrüman kayıtları, efektsiz | [▶ 0:53](https://etemkambur.github.io/motifwright/demo/4_reaper.mp3) |

**Skill burada neyi yapıyor, neyi yapmıyor:** Notaları (MIDI dosyasını) o üretiyor. Sesler sonradan, bu demo için yazılmış ayrı betiklerle yapıldı; onlar eklentinin içinde değil.

<sub>Ses kaynakları: 2, SuperCollider 3.14.1 ile yapıldı. 3, MuseScore Studio 4.7.8 ve MS Basic ses kütüphanesiyle (MIT; S. Christian Collins, Michael Cowgill, Frank Wen, Ethan Winer, Michael Schorsch). 4, REAPER'da Plogue sforzando ve VSCO 2 Community Edition kayıtlarıyla (CC0 1.0).</sub>

## Albümler
Bu araçlarla yapılmış üç kısa albüm: on beş parça, her biri aynı notalarla dört ayrı seste. **[Albüm sayfasında dinle](https://etemkambur.github.io/motifwright/)**

| <img src="images/almost-human.jpg" width="236" alt="Almost Human"> | <img src="images/one-last-job.jpg" width="236" alt="One Last Job"> | <img src="images/never-released.jpg" width="236" alt="Never Released"> |
|---|---|---|
| **Almost Human**<br>Bir makine, parça parça hissetmeyi öğrenir. | **One Last Job**<br>Emekli olmak isteyen bir ekip son bir işe girer. | **Never Released**<br>Var olmayan bir oyunun müziği. |

Kayıpsız WAV dosyaları [Releases](https://github.com/etemkambur/motifwright/releases) bölümünde. Kayıtlar [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ile paylaşılıyor; “Motifwright” adını yaz. Ses kaynakları ve lisansları albüm sayfasının altında.

## İçinde ne var
- **40 kural kartı:** armoni, melodi, form, aranje, ritim, ses ve miks; her birinin küçük bir Python tarifi var
- **36 enstrüman kartı:** ses aralığı, rahat bölge, vuruş gücüne tepki, ses kütüphaneleri (çoğu ücretsiz)
- **Araçlar:** niyet denetçisi, MIDI derleyici (aynı tohum aynı dosyayı verir), elle yazılmış notaları (JSON, istediğin kadar iz) MIDI'ye çeviren yazıcı, MIDI denetçisi, insanlaştırıcı, MIDI'yi yazı olarak gösterme, ses yüksekliği ve spektrum ölçümü, dikişsiz döngü, boş REAPER şablonu kurucu
- **Dört skill:** `studio` (çekirdek), `compose` (beste), `critique` (eleştiri), `save-taste` (zevkini kaydet)

## Kurulum
**Gerekenler**
- [Python](https://www.python.org/downloads/) 3.10 ya da üstü
- [Claude Code](https://code.claude.com/docs/en/setup) ya da `SKILL.md` dosyası okuyan başka bir araç
- Ses için bir müzik programı ve ses kütüphaneleri. **Bunlar depoda yok, kendin indirirsin**; bak: [Gerçek enstrüman sesiyle dinle](#gerçek-enstrüman-sesiyle-dinle).

**Claude Code için adımlar**
1. Terminal aç ve eklentiyi kur:
   ```text
   claude plugin marketplace add etemkambur/motifwright
   claude plugin install motifwright@motifwright
   ```
   Açık bir Claude Code oturumunda aynı komutlar `claude plugin` yerine `/plugin` ile başlar.
2. Python paketlerini kur:
   ```text
   pip install numpy scipy pyyaml librosa matplotlib
   ```
3. Müziğin için boş bir klasöre geç ve `claude` yazarak **yeni** oturum aç.
4. Kontrol et: `/motifwright` yaz. Dört skill listede görünmeli.

**Diğer araçlar:** Bu depoyu indir (yeşil **Code** düğmesi → Download ZIP), `skills/` içindeki dört klasörü yan yana aracın skill klasörüne kopyala.

## İlk deneme
Yeni oturumda şunu yaz:
```text
Piyano ve yaylılar için 30 saniyelik sakin bir menü döngüsü bestele.
```
Eline bir `.mid` dosyası geçer. **MIDI dosyasında ses değil, nota vardır.** Çift tıklarsan Windows onu eski hazır sesleriyle çalar; parçanın gerçek sesi o değildir.

## Gerçek enstrüman sesiyle dinle
Ses kütüphaneleri ve ses eklentileri bunun içinde gelmez, çünkü onlar yapanlarına ait. Skill bunları senin yerine indirmez ve yüklemez. İki yoldan birini seç:

**Hızlı yol, beş dakikada dinle.** Ücretsiz [MuseScore Studio](https://musescore.org/en) programını kur, `.mid` dosyasını onunla aç. İçinde basit hazır enstrümanlar var.

**İyi yol, gerçek kayıtlı enstrümanlar**
1. Bir müzik programı. [REAPER](https://www.reaper.fm/) 60 gün denenebilir, sonra kişisel lisansı 60 dolar. FL Studio, Ableton Live, Cubase gibi programlar da olur.
2. [Sforzando](https://www.plogue.com/products/sforzando.html) (ücretsiz): müzik programının içinde çalışır, `.sfz` ses dosyalarını açar.
3. [Virtual Playing Orchestra 3](https://virtualplaying.com/virtual-playing-orchestra/) (ücretsiz): yaylı, nefesli, bakır, piyano. *Wave Files* paketini (yaklaşık 600 MB) **ve** script paketlerinden birini indir, hepsini aynı klasöre çıkar.
4. `.mid` dosyasını müzik programına sürükle. Her kanala Sforzando koy ve uygun `.sfz` dosyasını aç; çello kanalına çello gibi.

Başka ücretsiz kütüphaneler: [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) (yaklaşık 3 GB), [Sonatina Symphonic Orchestra](https://github.com/peastman/sso). Gitar, bas, davul ve elektrik piyano için olanların adı enstrüman kartlarında. Her birinin lisansına bak.

Kütüphanelerinin yerini yapay zekâya söyle ("seslerim `D:\Sesler` klasöründe"). Kartlardaki klasörler yalnız örnektir. Ara adımlar müzik programına göre değişir; yazar REAPER kullanıyor, ötekiler denenmedi.

## Takılırsan
| Gördüğün | Yapman gereken |
|---|---|
| `No module named ...` | Yukarıdaki `pip install` satırını, `python` yazınca açılan Python ile çalıştır |
| Müzik programında ses yok | Kanalda henüz enstrüman yok; her kanala bir tane yükle |
| Skill'ler görünmüyor | Yeni oturum aç ya da `/reload-plugins` yaz |
| Alıştırma gibi duruyor | Neyin eksik olduğunu söyle ("melodi hiç yükselmiyor") ya da önce zevkini kaydet |

## Kullanım
- `İki dakikalık sakin bir menü döngüsü bestele; keçe piyano ve yaylılar, hafif hüzünlü.`
- `Şu parçayı eleştir: renders/menu/menu.wav`
- `Zevkimi kaydet: kuru piyano severim, uzun yankı istemem.`

Önce kısa bir eskiz yapar, tam parçaya geçmeden sana sorar.

## Dil
Skill'ler, iş akışları ve kural dizini iki dilde. Ayrıntılı kural, enstrüman ve stil kartları ile sekiz bilgi cildi Türkçe. Araç mesajları Türkçe; İngilizce karşılıkları `SKILL.md` içindeki listede.

## Sınırlar
- Derleyici üç kanallık bir iskelet yazar: melodi, akor, bas. Tek başına alıştırma gibi durur; asıl temayı ve partileri yapay zekâ `nota_yaz.py` ile yazar. Derleyici kural kartlarını kendisi uygulamaz; bunu kartlara bakarak yapay zekâ yapar.
- Hiçbir araç MIDI'yi REAPER projesine koymaz, enstrüman yüklemez. Bunu elle yaparsın.
- Yalnız enstrümantal. Vokal, söz ve ses üretimi yok.
- Duyamayan bir yapay zekâ ölçümle karar verir. Karar vermeden önce kendin dinle.
- Kartlardaki `C:\SoundBanks\...` gibi yollar örnektir. Kendi yolunu yazabilmen için ücretsiz kütüphanelerin adı verildi.

## v1.0'da ne denendi
- Araçların 83 otomatik testi geçiyor.
- Skill'i daha önce hiç görmemiş iki yapay zekâ birer dakikalık parça yazdı: re minör, 3/4 sakin bir döngü (İngilizce istek) ve re frigyen, 5/4 gergin bir mağara döngüsü (Türkçe istek).
- İlk sonuçlar düzgündü ama alıştırmaya yakındı. Eksik olan araç (`nota_yaz.py`) ve daha açık anlatım eklendi, mağara parçası yeniden yazıldı. Yazan yapay zekâ onu artık sade, teması kısa ama çalınabilir bir oyun parçası sayıyor. Parça `skills/studio/kb/intents/_ORNEK_NOTA.json` içinde.
- Bu denetimler notalar üzerinden yapıldı, REAPER şablonu bunların içinde yoktu.
- Demo ve on beş albüm parçası sonradan yapıldı. Yazar her parçayı dinleyip onayladı; başkaları henüz denemedi.

## Güncelleme
`claude plugin marketplace update motifwright`, ardından `claude plugin update motifwright@motifwright`. Güncelleme eklenti klasörünü yeniler; kendi `TASTE.md` ve niyet dosyalarını proje klasöründe tut.

## Lisans
Skill'ler ve araçlar [MIT](LICENSE) lisanslı. Kayıtlar (demo ve albümler) ve kapak resimleri [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) lisanslı; kullanırken "Motifwright" adını yaz.

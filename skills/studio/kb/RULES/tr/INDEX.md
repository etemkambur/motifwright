# Kural İndeksi (ajan ÖNCE bunu okur, sonra yalnızca ihtiyaç duyduğu 4-6 kartı açar)

Güvenilirlik: kart parametreleri başlangıçta `sezgisel`; lab/render ölçümüyle `ölçüldü` olur.
Durum: **40/40 kart `test_edildi`**: Faz 0 pilotu (Kural 38) + Faz 1 (22 kural) + Faz 2 (13 kural) + Faz 3 (4 kural).

Kartların kendisi (`RULES/rule_NN.yaml`) Türkçedir; aşağıdaki ad ve anlam sütunları özettir. Kategori ve etiket değerleri kartların içindeki tanımlayıcılardır. `styles/*.yaml`, `instruments/*.yaml` ve `volumes/*.md` de yalnız Türkçedir.

| # | Kural | Anlamı | Faz | Cilt | Kategori | Etiketler | Çakışır |
|---|---|---|---|---|---|---|---|
| 1 | Hipnotik Ostinato + Beklenmedik Zaman Takılması | Sabit ostinato kulağı alıştırır, kısa bir takılma sarsar. | Faz 1 | 2 | `ritim` | `ritim`, `doku`, `glitch` | 29, 30 |
| 2 | Ön-Patlama Vakumu | Doruktan bir iki vuruş önce yankı dahil her şey kesilir. | Faz 1 | 2 | `form` | `dinamik`, `gecis`, `teknik` | 7 |
| 3 | Ağır Gövdeli Sub-Bass ile Kırılgan Üst Melodi Kontrastı | Devasa bir alt temel ile ince bir üst melodi, arası boş. | Faz 1 | 2 | `doku` | `bas`, `melodi`, `kontrast` | 19 |
| 4 | Bant Kirliliği & Organik Perde Dalgalanması | Wow, flutter ve bant kiri örneklerin steril perdesini kırar. | Faz 2 | 3 | `ses_tasarimi` | `analog`, `perde`, `bant` | 19, 27 |
| 5 | Rezonanslı Low-Pass Filtre Süpürmeleri | Karanlık armonik yatak 16–32 ölçüde açılır, gerilim kurar. | Faz 2 | 3 | `ses_tasarimi` | `filtre`, `otomasyon`, `gerilim` | 33 |
| 6 | Senkoplu Off-Beat Groove ve Negatif Ritim | Vuruş yarım vuruş erken gelir, beklenen birinci vuruş boş kalır. | Faz 1 | 2 | `ritim` | `ritim`, `senkop`, `groove` | - |
| 7 | Dramatik Dinamik Uçurumlar | Fısıltı düzeyinde ince bir bölümün ardından bir anda tam kadro. | Faz 1 | 2 | `form` | `dinamik`, `makro_form`, `doruk` | 2 |
| 8 | Yarı Hız Kırılması | Trampet yalnız 3. vuruşa geçer; BPM aynı, his yarı hız. | Faz 1 | 2 | `ritim` | `ritim`, `form`, `half_time` | 31 |
| 9 | Enstrümanlar Arası Soru-Cevap Paslaşması | İki enstrüman ya da grup bir cümleyi sırayla paslaşır. | Faz 1 | 2 | `melodi` | `melodi`, `dialog`, `doku` | 16 |
| 10 | Oktav ve Tessitura Kaydırma | Aynı motif bir oktav taşınır; sıcaklık ve enerji değişir. | Faz 1 | 1 | `melodi` | `melodi`, `enerji`, `register` | 34 |
| 11 | Çıkarma Yöntemi & Negatif Alan | Doruk anında katmanlar çekilir, çıplak melodi ve ağır sub kalır. | Faz 1 | 2 | `form` | `form`, `doruk`, `bosluk` | 22 |
| 12 | Tersine Çevrilmiş Geçişler | Ters çevrilmiş yankı dinleyiciyi sonraki bölüme çeker. | Faz 1 | 2 | `doku` | `gecis`, `reverse`, `reverb` | - |
| 13 | Mikro-Doku ve Hayalet Katmanlar | Çok kısık seyrek ayrıntılar dikkati çalmadan derinlik katar. | Faz 2 | 3 | `doku` | `detay`, `stereo`, `ear_candy` | - |
| 14 | Çok Perdeli Dramatik Ark | Sahte final, çöküş, ardından motif yeni bir modda döner. | Faz 1 | 2 | `form` | `form`, `aldatma`, `modulasyon` | 15 |
| 15 | Sahte Giriş & Kontrast Açılış | Dar bantlı küçük bir solo açılış, ardından tüm spektrum. | Faz 1 | 2 | `form` | `form`, `aldatma`, `acilis` | 14 |
| 16 | Polifonik Kontra-Melodi | İkinci bağımsız melodi ana melodinin boşluklarını doldurur. | Faz 1 | 7 | `melodi` | `melodi`, `polifoni`, `doku` | 9, 26 |
| 17 | Dinamik Alan Daraltma ve Genişletme | Stereo alan doruktan önce daralır, dorukta açılır. | Faz 2 | 4 | `miks` | `stereo`, `gecis`, `miks` | 38 |
| 18 | Gerçek Zamanlı Tını Dönüşümü | Notalar değişmeden tek bir yüzeyin tınısı başkalaşır. | Faz 2 | 3 | `ses_tasarimi` | `tini`, `otomasyon`, `sentez` | - |
| 19 | Gölge Bas Katmanlama | Temiz sub ile küçük hoparlörde duyulan üst bas katmanı. | Faz 2 | 3 | `ses_tasarimi` | `bas`, `katman`, `spektrum` | 3, 4 |
| 20 | Pedal Bas & Sabit Motif Üzerinde Armonik Yeniden Renklendirme | Bas ve motif sabit kalır, aradaki akorlar renk değiştirir. | Faz 1 | 1 | `armoni` | `armoni`, `pedal`, `reharmonization` | - |
| 21 | Organik-Sentetik Doku Çarpıştırma | Sıcak akustik ses keskin analog sentezle yan yana gelir. | Faz 2 | 3 | `doku` | `doku`, `analog`, `kontrast` | 36 |
| 22 | Kademeli Katman Soyma | Fade-out yerine her 4 ölçüde bir enstrüman sahneden çekilir. | Faz 1 | 2 | `form` | `form`, `kapanis`, `outro` | 11 |
| 23 | Poliritmik & Polimetrik Döngü Çarpışması | Farklı uzunluktaki döngüler birbirinin yanından kayar. | Faz 1 | 2 | `ritim` | `ritim`, `poliritim`, `metre` | 29 |
| 24 | Kromatik Medyant Geçişleri | Ortak bir ses korunarak uzak bir akora sıçranır. | Faz 1 | 1 | `armoni` | `armoni`, `medyant`, `renk` | - |
| 25 | Asılı Kalan Çözülmemiş Armoni | Bölüm V→I yerine sus ya da renkli bir akorda askıda biter. | Faz 1 | 1 | `armoni` | `armoni`, `gerilim`, `kapanis` | 40 |
| 26 | Heterofonik Melodi Katmanlama | Bir parti melodiyi sade söyler, diğeri hızlı süslerle çevreler. | Faz 1 | 7 | `melodi` | `melodi`, `doku`, `sus` | 16 |
| 27 | Kanonik Gecikmeli Takip | İkinci enstrüman aynı çizgiyle 1 ya da 2 ölçü sonra girer. | Faz 1 | 7 | `melodi` | `melodi`, `kanon`, `polifoni` | 4 |
| 28 | Ters Yönlü Melodik Hareket | Melodi ile bas zıt yönlere hareket eder. | Faz 1 | 7 | `armoni` | `armoni`, `melodi`, `voice_leading` | - |
| 29 | Tek Ölçülük Metrik Kırılma | Yerleşmiş 4/4 içinde tek bir 3/4 ya da 5/4 ölçü. | Faz 1 | 2 | `ritim` | `ritim`, `metre`, `kirilma` | 1, 23 |
| 30 | Unquantized 'Sarhoş' Mikro-Zamanlama | Bazı partiler bas ve kick nabzının hafif gerisinden çalar. | Faz 3 | 5 | `performans` | `performans`, `zamanlama`, `insan` | 1 |
| 31 | Tempo Haritası İvme Eğrileri | Bölümler arasında yumuşak hızlanma ve yavaşlama. | Faz 3 | 5 | `performans` | `performans`, `tempo`, `rubato` | 8 |
| 32 | Hayalet Vuruşlar ve Dinamik Aksan Kaydırma | Güçlü aksanlar ile neredeyse fısıltı vuruşlar. | Faz 3 | 5 | `performans` | `performans`, `dinamik`, `velocity` | - |
| 33 | Paralel Bant Doygunluğu ve Ezme | Ezilmiş kopya ağırlık katar, kuru sinyal vuruşunu korur. | Faz 2 | 4 | `miks` | `miks`, `doygunluk`, `paralel` | 5 |
| 34 | Spektral El Değiştirme | Aynı malzeme başka enstrümana geçer, renk tazelenir. | Faz 2 | 3 | `doku` | `doku`, `spektrum`, `orkestrasyon` | 10 |
| 35 | Geçici Atak Şekillendirme Kontrastı | Yavaş kabaran katman ile keskin katman birbirini maskelemez. | Faz 2 | 3 | `ses_tasarimi` | `atak`, `zarf`, `kontrast` | - |
| 36 | Armonik Overton Zenginleştirme | Eklenen harmonikler saf sub basını küçük hoparlörde duyurur. | Faz 2 | 4 | `miks` | `miks`, `harmonik`, `kucuk_hoparlor` | 21 |
| 37 | Pre-Delay ile Derinlik Sahnelemesi | Farklı pre-delay değerleri partileri öne ya da arkaya koyar. | Faz 2 | 4 | `miks` | `miks`, `reverb`, `derinlik` | 39 |
| 38 | Mid/Side EQ Frekans Temizliği | Alt geçiş frekansının altındaki yan enerji temizlenir. | Faz 0 (pilot) | 4 | `miks` | `miks`, `stereo`, `mono`, `PILOT` | 17 |
| 39 | Dinamik Reverb Ducking | Melodi çalarken yankı kısılır, boşluklarda açılır. | Faz 2 | 4 | `miks` | `miks`, `reverb`, `dinamik` | 37 |
| 40 | Hafızada İz Bırakan Çözülme Kapanışı (+ `K40-v2` Armonik/Tını İmzası) | Doruktan sonra yalnız ana motifin yavaş, kırılgan yankısı kalır. | Faz 3 | 5 | `form` | `form`, `kapanis`, `leitmotif`, `armonik_imza` | 25 |

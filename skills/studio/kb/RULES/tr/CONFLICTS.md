# Kural Etkileşim Matrisi

Tipler: **hard** = aynı bölümde birlikte kullanılamaz / biri kazanır · **budget** = ortak bütçe (parça başına toplam sınırı) · **scope** = kapsam sınırı (hangi bus/bant) · **soft** = birlikte yazılırsa gerekçe gerekir · **ref** = tutarlı olmalı

| A | B | Tip | Not |
|---|---|---|---|
| 1 | 29 | soft | Aynı bölümde metrik kırılma + takılma = okunamayan ritim |
| 1 | 30 | soft | Ostinato yapısı kaymayla dağılabilir; bas/kick lock'ta kaymayı uygulama |
| 2 | 7 | soft | 7 makro form, 2 teknik uygulama: birlikte kullanılırsa 2 yalnızca 7'nin hemen öncesi |
| 3 | 19 | ref | 19, 3'ün frekans-spektrum uygulamasıdır; birlikte tutarlı olmalı |
| 4 | 19 | scope | Sub katmanında ±cent detune yasak (faz vurması) |
| 4 | 27 | soft | Detune'lu katmanlarda kanonik netlik bozulur |
| 5 | 33 | soft | Paralel doygunluk rezonansı daha da şişirir; send seviyesini düşür |
| 8 | 31 | soft | Aynı bölümde tempo haritası eğrisiyle birleşirse 'algılanan' ve 'gerçek' tempo karışır |
| 9 | 16 | soft | Soru-cevap + kontra-melodi aynı kadroda gereksiz meşgul olur |
| 10 | 34 | soft | Spektral el değiştirme ile aynı bölümde: biri seçilmeli |
| 11 | 22 | soft | 11 = DORUK anında çıkarma; 22 = OUTRO'da kademeli soyma. Birbirini ikame etmez |
| 14 | 15 | budget | 14 + 15 aynı 'beklenti aldatma' bütçesinden yer: parça başına toplam ≤ 2 |
| 16 | 26 | soft | 26 ile aynı kadroda çok meşgul olur |
| 17 | 38 | hard | 17 asla 140 Hz altını genişletmez; 38 ile çelişki = 38 kazanır |
| 21 | 36 | scope | Piyano bus'ında 4 kHz sertlik hedefi bu kurala uygulanmaz; sadece ilgili bus'ta |
| 23 | 29 | soft | 29 ile aynı bölümde ritim okunamaz hale gelir |
| 25 | 40 | soft | 40 ile birlikte kapanış çok 'havada' kalabilir; ikisinde de çözüm ipucu bırak |
| 37 | 39 | soft | Ducking ile birlikte kullanılırsa pre-delay'i sabit tut |

## Sıra kuralları (reçete uygulama sırası)
1. **Kural 30**: önce yaylı/enstrüman atak telafisi (Cilt 6 lab ölçümü), SONRA laid-back kayması.
2. **Kural 5**: filtre Q otomasyonu ile kazanç telafisi aynı anda yazılır.
3. **Kural 38** her zaman son: 140 Hz altı mono kilidi diğer tüm stereo kurallardan (17, 13, 36) sonra uygulanır ve onları geçersiz kılar.
4. **Kural 32**: SFZ velocity→dB tablosu yoksa uygulanmaz.
5. **Kural 40**: motif DNA kaydı yoksa uygulanmaz.

## Parça başına bütçeler
- Kural 14 + 15 toplamı ≤ 2
- Kural 2 ≤ 2, Kural 7 ≤ 2 (aynı ayrıntı: 2'yi 7'nin hemen öncesine bağla)
- Kural 29 ≤ 1 / 8-16 ölçü
- Birincil kural sayısı: parça başına 4-6; en az 1 'o parçaya özel' kural (bkz. TRACK_BRIEFS/_TEMPLATE.yaml)

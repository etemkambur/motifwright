# Kısıtlama kartları (alışkanlık kırıcı)

Yaratıcılık kısıtla artar. Her parça `intents/*.json` içinde `global.kisitlama_karti` olarak **bir** kart taşır. Seçim: `kart no = (seed % kart_sayısı) + 1`. Ajan seçilen kartı değiştirmez; kullanıcı isterse yeniden çekilir.

1. İlk 16 ölçüde davul/perküsyon yok.
2. Melodi yalnızca 5 farklı perde sınıfı kullanır.
3. Parçanın tonik akoru ilk 24 ölçüde hiç duyulmaz.
4. Tek bir akor ilerlemesi parça boyunca tekrar etmez (en fazla 2 kez).
5. Doruk, parçanın %60'ından önce gelmez.
6. Bas, ilk bölümde yalnızca iki farklı nota çalar.
7. Hiçbir bölüm 8 ölçülük katı olmaz (7, 9, 10, 12, 14 ölçülük bölümler).
8. Ana motif yalnızca ters çevrilmiş (inversion) hâliyle başlar, düz hâli en geç doruğa kadar bekler.
9. Açılış enstrümanı portföydeki diğer parçalarda ilk 3 sırada kullanılmamış olmalı.
10. Parça sessizlikle biter (son 4 ölçü yalnızca reverb kuyruğu ve tek nota).
11. Stereo alan ilk yarıda mono, ikinci yarıda genişler (140 Hz üstü).
12. Hiçbir akorun kökü bas olarak çalmaz (ters çevrilimler / pedal).
13. Ritim iskeleti tek bir polimetrik katman içerir.
14. Melodide 2 ölçüden uzun sessizlik en az 3 kez bulunur.
15. Tek bir enstrüman 3 farklı rol üstlenir (bas, melodi, doku).
16. Dinamik zirve piano değil, bir sessizlik anında hissedilir (öncesi ve sonrası kontrast).
17. Yalnızca modal bir renk (dorian, lydian veya phrygian) kullan; fonksiyonel dominant yok.
18. Parçada tek bir yüksek frekans parlaması vardır (< 8 ölçü).
19. Bir katman parça boyunca tek bir nota çalar (drone) ve her bölümde farklı tınıya girer.
20. Tempo parça boyunca sabit değildir; en az 2 yön değişimi (accelerando/ritardando).
21. Melodinin ilk notası parçanın son notasıdır (dairesel kapanış).
22. Tüm parça 3 enstrümanla yazılır; kadro büyümez, roller değişir.
23. Ritim, melodiden önce yazılır; melodi yalnızca ritmin boşluklarında oturur.
24. Ana melodi tek bir oktavda kalır (12 yarım ses), enerji kadro ve ritimle değişir.

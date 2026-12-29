# instruments/ — enstrüman kartları

Her faz enstrümanları da araştırır: kural kartlarına ek olarak o fazın enstrüman kartlarını doldurur.
Kart başına ≥ 2 benzersiz kaynak; `e_banka_ve_lab` bölümü Faz 0 lab verisine (`lab/*.json`) dayanır.
`aralik_pratik` sayısal ve `anahtar_kelimeler` doluysa `tools/lint_midi.py` yerleşik aralık tablosu yerine bunu kullanır — ajan öğrendikçe linter sıkılaşır.

**Kartlardaki yollar örnektir.** `C:\SoundBanks\...` ve `C:\Program Files\...`, yazarın ücretsiz ses kütüphanelerini ve eklentileri tuttuğu yerlerdir; kendi yollarınla değiştir. Kartlarda geçen kütüphaneler: Sonatina Symphonic Orchestra (SSO), Virtual Playing Orchestra 3 (VPO3), VSCO 2 Community Edition, jRhodes3d, Upright Piano KW, FSS Steel String Guitar, Spanish Classical Guitar, EGuitarFSBS, FingerBassYR, Glass, Ocarina, Ukulele, Swirly Drums, Big Little Bass, Osiris Piano, Mikor Piano Felt. Kütüphaneler bu depoda yoktur; her birinin lisansını kendin denetle.

Kartlar (`*.yaml`) yalnız Türkçedir. Kartlarda adı geçen bazı ölçüm dosyaları (`lab/sfz_*.json` gibi) yayımlanmadı.

| Faz | Enstrümanlar |
|---|---|
| 1 | piyano, arp, marimba/mallet, flüt, obua, klarnet, keman, sentez lead |
| 2 | kontrbas, pizzicato, timpani, perküsyon, sub sinüs, analog pad (TAL-U-No-62), fagot, tuba |
| 3 | viyola, çello, korno, trompet, trombon, koro, yaylı topluluğu yazımı |

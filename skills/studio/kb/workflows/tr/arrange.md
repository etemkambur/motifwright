# Aranje (yalnız aranje kurallarını uygula ya da değiştir)

1. İlgili `intents/<parca_id>.json` dosyasını oku; armoni/melodi katmanlarına DOKUNMA.
2. `RULES/tr/INDEX.md` + yalnızca değişecek kuralların kartları. `RULES/tr/CONFLICTS.md` çakışmalarını kontrol et.
3. Kural değişikliklerini intent'e işle, `director.py validate` geçir.
4. Yeni MIDI üret → kuralların reçetesini uygula (derleyici kendiliğinden uygulamaz) → `lint_midi.py` → 20-30 sn dilim → kullanıcı onayı bekle.
5. Değişiklik gerekçesini parça klasöründeki `NOTES.md`'ye ekle.

# recipes/ — çalışan reçete taslakları

Her kural için `rule_NN.py`. Standart:
- `python recipes/rule_NN.py --seed 1` → `recipes/out/rule_NN_seed1.mid` (veya `.rpp`/ReaScript) üretir.
- MIDI üreten reçeteler `tools/midiio.py` kullanır ve `tools/lint_midi.py`'dan hatasız geçer.
- Dosya başında: kural no, kısa açıklama, parametreler (güvenilirlik etiketli), kabul testi özeti.
- Rastgelelik yalnızca `random.Random(seed)`.
- Komutlar `kb/` klasöründen çalıştırılır. Reçeteler demodur: kendi kısa MIDI'lerini üretir, senin parçanı değiştirmez.
- Karttaki `bolumler.c_reaper_recete` bu kodun özeti + REAPER/plugin parametreleridir.

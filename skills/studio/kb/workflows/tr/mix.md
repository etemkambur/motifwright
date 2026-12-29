# Miks ve mastering (hedefleri `TARGETS.json` ile ölçerek doğrula)

1. Önkoşul: parçanın MIDI/aranje aşaması onaylı. `volumes/CILT_04_miks_mastering.md`, `volumes/CILT_06_donanim_haritasi.md` (ikisi de Türkçe) ve `tr/TARGETS.md` oku.
2. `templates/base_project.RPP` bus yapısını (kopyası üzerinde) kullan; kural 38 (140 Hz altı mono) en son uygulanır.
3. Render al → `python tools/measure.py <wav> --bpm <bpm> --ogg`; piyano bus'ı ayrı dışa aktarıp `--bus piano_bus` ile ölç.
4. `python tools/visualize.py <wav> --out <png>` ile görsel üret; enerji eğrisini oku.
5. Sonuçları kanıt olarak göster (PASS/FAIL tablosu). FAIL'ı düzeltmeden "bitti" deme.
6. Oyun modu: loop export'u (`tools/make_loop.py`, sarılan kuyruk) ve OGG sonrası true peak.

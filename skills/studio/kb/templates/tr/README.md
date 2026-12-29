# templates/ — sabit proje şablonu (Faz 0.8)

İki hazır şablon var: `base_project.RPP` (ReaPlugs ve CHOWTapeModel) ve `base_project_v4.RPP` (ayrıca Dragonfly Reverb, TDR Nova, TDR Kotelnikov, ValhallaSupermassive). Şablonlar yalnız yönlendirme ve efekt zinciridir; enstrüman yüklemez, nota içermez. Asıl dosyayı değil bir kopyasını aç.

`base_project.RPP` ve onu üreten `tools/build_base_rpp.py` Faz 0'da yazıldı; ikinci şablonu `tools/build_base_rpp_v4.py` üretir. Tüm reçeteler aynı yönlendirmeyi varsayar; bu yüzden şablon sabittir ve sürümlenir.

## Şablonun içermesi gerekenler
- **Bus yapısı:** Drums/Perc, Bass (Sub + Mid-Bass ayrı iz), Piano bus (4 kHz sertlik ölçümü için ayrı), Strings/Orch, Synth/Pad, FX/EarCandy, Melody bus.
- **Send/Return:** Reverb A (kısa), Reverb B (uzun, pre-delay parametreli), Parallel Tape (CHOWTapeModel), NY Compression send.
- **Master zinciri:** ReaEQ (M/S: 140 Hz altı mono) → ReaComp (hafif) → ReaLimit (tavan −1.0 dB) ; ölçüm için render sonrası `measure.py`.
- **Renk kodu ve isimlendirme:** iz adları `lint_midi.py` aralık eşlemesiyle uyumlu olmalı (ör. "Cello", "Violin", "Piano", "Sub Bass").
- **Gain staging:** tüm kaynaklar −18 dBFS RMS civarı hedefli giriş; bus başı headroom kaydı.
- **PDC/oversampling/dither** notları.
- **Tempo haritası alanı** (Kural 31 için) ve marker'lar (bölüm başları).

Ajan, ReaScript ile üretmeyi dener; RPP metin biçimi yeterliyse `build_base_rpp.py` düz metin üretir. Mevcut kullanıcı proje şablonları varsa onlar korunur, üzerine yazılmaz.

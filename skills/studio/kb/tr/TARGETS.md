# Hedefler ve ölçüm kapsamları

Makine okunur sürüm: `TARGETS.json`. `measure.py` bu dosyadan okur. `null` = henüz belirlenmedi (uydurma yok).

| Metrik | Kapsam | Hedef | Etiket | Not |
|---|---|---|---|---|
| True peak | Master (ve OGG encode sonrası) | ≤ −1.00 dBTP | kural | Kayıplı encode sonrası yeniden ölçülür; gerekirse headroom artır |
| Integrated LUFS | Master | **−22.0 .. −14.0 LUFS** (genel baz; stil/parça bazlı esnek) | ölçüldü | Yazarın REAPER referans setinin p10–p90 aralığı; farklı tarzlarda `--targets` / stil profiliyle geçersiz kılınabilir |
| LRA | Master | **4.0 .. 14.0 LU** (genel baz; stil/parça bazlı esnek) | ölçüldü | Aynı setin p10–p90 aralığı (EBU Tech 3342) |
| 4 kHz üstü enerji oranı | **YALNIZCA piyano bus'ı** | ≤ %0.05 | sezgisel | Master'a genellenmez; Kural 21/35/36/13 ile çelişmesin diye bus bazlı |
| 140 Hz altı yan/orta enerji | Master | ≤ −20 dB | sezgisel | Kural 38; mono kilidi |
| Mono toplama kaybı | Master | ≥ −1.5 dB | sezgisel | Telefon/mono oyun hoparlörü uyumu |
| Keçe yumuşatma odağı | Piyano bus'ı | 3.6 kHz civarı | sezgisel | EQ reçetesi Cilt 4'te; sertlik ölçütü yukarıdaki 4 kHz oranı |

## Genel baz ve sınırı
`TARGETS.json` içindeki `master` bölümü, yazarın karanlık/psychedelic tarzdaki 11 parçalık REAPER setinden ölçüldü. Her tarz için doğru değildir. Farklı bir tarzda `styles/*.yaml`, `--bus` ya da `--targets` ile geçersiz kıl; en iyisi kendi beğendiğin referanslardan baz çıkarmaktır (`tools/measure.py --baseline`).

## `v2_botanic_cosmic` ve `v2_ambient_beatless` hazır ayarları (sakin ambient tarz)
- **Baz:** Karanlık/psychedelic `master` bazı bu tarz için kullanılmaz. Baz, bu estetiğe uyan kullanıcı referanslarından (`workflows/tr/reference-analysis.md`) ya da kullanıcının onayladığı ilk parçalardan kalibre edilir.
- **Sezgisel uyarı modu (`WARN`):** Kalibre edilene kadar bant yüzdeleri (`1–4 kHz %8–16`, `4–10 kHz %0.2–1.0`), LRA (`4.0–7.5 LU` ambient / `6.0–10.0 LU` / `5.5–9.0 LU` fırtına) ve çekirdek dinamik aralıkları (`>= 8 dB` / `>= 7.5 dB`) **`sezgisel`** etiketlidir ve sapmalar **`FAIL` değil `WARN`** olarak raporlanır (dinamiklerin yapay şişirilmesini önlemek için).
- **Sert teknik kapılar (`FAIL`):** `true_peak_dbtp <= -1.0 dBTP`, `low140_side_to_mid_db <= -20 dB`, `mono_fold_loss_db >= -1.5 dB`, `intro_silence_s <= 3.0 sn`, `outro_tail_s <= 3.0 sn` (`-60 dBFS` eşiğine düşüş), `mid_track_silence_count == 0` (`< -50 dBFS` parça içi yapay sessizlik yasak).

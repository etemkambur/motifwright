# Targets and measurement scopes

Machine-readable version: `TARGETS.json`. `measure.py` reads from that file. `null` = not set yet (nothing invented).

| Metric | Scope | Target | Tag | Note |
|---|---|---|---|---|
| True peak | Master (and after OGG encode) | ≤ −1.00 dBTP | kural | Measured again after lossy encode; add headroom if needed |
| Integrated LUFS | Master | **−22.0 .. −14.0 LUFS** (general base; flexible per style/piece) | ölçüldü | p10–p90 range of the author's REAPER reference set; can be overridden with `--targets` / a style profile for other styles |
| LRA | Master | **4.0 .. 14.0 LU** (general base; flexible per style/piece) | ölçüldü | p10–p90 range of the same set (EBU Tech 3342) |
| Share of energy above 4 kHz | **Piano bus ONLY** | ≤ 0.05% | sezgisel | Not generalised to the master; per bus so it does not contradict rules 21/35/36/13 |
| Side/mid energy below 140 Hz | Master | ≤ −20 dB | sezgisel | Rule 38; mono lock |
| Mono fold-down loss | Master | ≥ −1.5 dB | sezgisel | Compatibility with phone/mono game speakers |
| Felt softening focus | Piano bus | around 3.6 kHz | sezgisel | EQ recipe in Volume 4; the harshness criterion is the 4 kHz share above |

## The general base and its limit
The `master` section of `TARGETS.json` was measured from the author's REAPER set of 11 pieces in a dark/psychedelic style. It is not right for every style. For another style override it with `styles/*.yaml`, `--bus` or `--targets`; best is to build a base from references you like yourself (`tools/measure.py --baseline`).

## The `v2_botanic_cosmic` and `v2_ambient_beatless` presets (calm ambient style)
- **Base:** The dark/psychedelic `master` base is not used for this style. The base is calibrated from user references that fit this aesthetic (`workflows/reference-analysis.md`) or from the first pieces the user approves.
- **Heuristic warning mode (`WARN`):** Until calibrated, the band percentages (`1–4 kHz 8–16%`, `4–10 kHz 0.2–1.0%`), LRA (`4.0–7.5 LU` ambient / `6.0–10.0 LU` / `5.5–9.0 LU` storm) and core dynamic ranges (`>= 8 dB` / `>= 7.5 dB`) are tagged **`sezgisel`** and deviations are reported as **`WARN`, not `FAIL`** (to avoid inflating dynamics artificially).
- **Hard technical gates (`FAIL`):** `true_peak_dbtp <= -1.0 dBTP`, `low140_side_to_mid_db <= -20 dB`, `mono_fold_loss_db >= -1.5 dB`, `intro_silence_s <= 3.0 s`, `outro_tail_s <= 3.0 s` (falling to the `-60 dBFS` threshold), `mid_track_silence_count == 0` (artificial silence inside the piece `< -50 dBFS` is forbidden).

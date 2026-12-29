# Critique (fresh context, hard checklist, evidence-based diagnostic score)

This workflow should run in a FRESH chat (not in the composing context). Your role: a ruthless but fair, evidence-based critic. Commands run from the `kb/` folder.

## 0. Calibration (against score inflation)
- **Role of the score:** The score (0–10) is **NOT** a pass target ("must get at least 8"); it is only a **diagnostic tool** showing which layer has the problem.
- **Pass criterion:** Whether the piece passes is decided not by the score but by the **Hard Checklist** below and **the user's ear**.
- **Anchor:** If there are older pieces the user has rated or disliked, score them blind first; if the critic scores them clearly higher, tighten the rubric.

## 1. Input and evidence requirement
- Input: the piece folder (`NOTES.md`, intent JSON, render WAV, `measure.py`/`similarity.py` outputs, `visualize.py` PNG, `midi_view.py` output).
- **Evidence requirement (mandatory):** Give **no score to any item** that shows no measurement (`measure.py` / `lint_midi.py` / `similarity.py`), graph (`visualize.py` PNG) or `midi_view.py` evidence; mark that item directly as **`kanıtsız`** (no evidence). With MIDI only, the input is `NOTES.md`, the intent JSON, the MIDI, and the `lint_midi.py`, `midi_view.py` and `melody_metrics.py` outputs; gate 2 of the checklist, the audio items and `similarity.py` (it needs cards made from audio) stay `kanıtsız`: that is neither a pass nor a fail.

## 2. Hard Checklist (pass gate)
1. `lint_midi.py` 0 errors. If the style sets a melody ceiling, with `--melody-ceiling` (only `* Melody`/`* Lead` tracks).
2. `measure.py` hard gates `PASS` (`TARGETS.json`, with the `--bus` that fits the piece): `true_peak <= -1.0 dBTP`, `low140_side_to_mid <= -20 dB`, `mono_fold >= -1.5 dB`; in the calm ambient presets also `intro_silence_s <= 3.0 s`, `outro_tail_s <= 3.0 s`, `mid_track_silence_count == 0`.
3. Heuristic targets (`lra_lu`, `band_1k_4k_pct`, `band_4k_10k_pct`, `energy_curve_range_db`) are read as **`WARN`** until calibrated; no artificial inflating of dynamics.
4. **Three risks:**
   - **Variety of form and length (`FM#11`):** Are all sections multiples of 8 (yes is a bad sign: mechanical form)? Does `director.py portfolio` warn about similar form ratios?
   - **Real dynamics:** If the style sets a velocity ceiling, is there real expressive range under it through `CC11`/`CC1` curves, sustain pedal, micro-timing and sample layer changes?
   - **Beatless ambient pieces:** Low LRA does not count as an error; instead verify an **evolution metric** (change of harmonic rhythm, filter/centroid movement, register widening, density curve).

## 3. Diagnostic scoring (0–10, each item with 1–2 sentences of evidence)
- Clarity of motif/phrase (4–8 bar macro phrase, no mechanical repetition)
- Tension-release balance (for an ambient piece, the evolution curve)
- Texture variety and band sharing (in game music the `2–5 kHz` effects area stays sparse, `150–600 Hz` warm body)
- Peak of the energy curve and expressive range (`CC11`/`CC1` + rolled chords)
- Harmonic interest (the same `IV→iv` / `bVI→bVII→I` opening in ≤ 3 pieces of a set)
- Feel of human performance (`midi_view.py` + laid-back + sustain)
- Mix clarity and noise floor (`noise_floor_hf_flatness_gt8k`, no unwanted hiss)
- Risk of cliché/AI pattern (items of `FAILURE_MODES.md`)
- Similarity to other pieces (`similarity.py` + `director.py portfolio`)

## 4. Limits on revisions and variants
- The critic proposes **at most 3 concrete fixes**; each states which layer it belongs to (`brief/form/harmony/arrangement/performance/mix`). A problem in an upper layer is not solved by patching a lower one.
- The agent re-renders **at most 2 rounds**; then the decision goes to the user (endless improvement loops are forbidden).
- Only for pieces that turn out to have problems, **2–3 full variants** are made and offered to the user to choose.

## 5. Rule usage and the user's decision
- Look at the `director.py usage` output: is there a rule the style bans, or rule bloat? Are the rules written in the intent really audible in the piece (the compiler does not apply them by itself)?
- The decision is the user's. Offer to add the user's reason for approval/rejection to `TASTE.md` as one line.

## 6. Extra checks (when the intent or brief defines them)
1. **Bare skeleton test:** Is there `melody_metrics.py` evidence? Does the bare melody + bass + basic chords carry the feeling by itself?
2. **`golden_moment` and `breakdown`:** Does the single golden moment really happen only once and strongly? In pieces `>= 180 s`, does the breathing section give real relief?
3. **FM#16–18:**
   - **FM#16 (consecutive timbre repetition and narrow palette):** Does `director.py portfolio` / `similarity.py` report the same opening instrument in consecutive pieces or `palet_jaccard > 0.50`?
   - **FM#17 (pad wall and breathless lead):** Did `lint_midi.py` report `LEAD_OVERUSE` (>65%) or `REPETITIVE_LOOP` (>16 bars)? Did `measure.py --pad-stem` report `PAD_WALL` (>85%)?
   - **FM#18 (tempo and meter clustering):** Do consecutive pieces clash with `|ΔBPM| <= 6` and the same meter?
4. **Calm acoustic presets (`TARGETS.json`):** With the `v4_cozy_organic` or `v4_intimate_dry` target, verify `mid_track_silence_v4_count == 0` (`< -68 dBFS` and `>= 3.0 s`; natural 1–2 s piano/breath gaps are not penalised) and `noise_floor_hf_flatness_gt8k` (conditional on `air_>10k > 0.15%`).
5. **Template conformity:** Does the project keep the mix architecture of the chosen template (reverbs, bus EQs, master chain)?

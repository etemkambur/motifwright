# Lab (Phase 0) — building the agent's "ear" from measurement

Outputs are written into this folder; all carry `guvenilirlik: ölçüldü` and are summarised into Volume 6.

This repository contains only `velocity_table*.json` and `cc_response*.json`; they were measured on the author's computer. Measure again with your own libraries. The other files below were not published.

| File | Produced by | Content |
|---|---|---|
| `baseline.json` | `tools/measure.py --baseline <parça klasörü> --out lab/baseline.json` | p10-p90 range of LUFS/LRA/true peak/crest/stereo/mono/bands of reference pieces |
| `sfz_sso.json`, `sfz_vpo3.json`, `sfz_vsco2ce.json` | `tools/lab_scan_sfz.py C:\SoundBanks\<banka> --out ...` | region count, key range, velocity layers, **missing samples**, ampeg_attack |
| `notes/` | REAPER render (the agent writes) | single-note renders `<enstruman>_v<vel>.wav` (velocity 16…127 step by step) |
| `velocity_table.json` | `tools/lab_analyze_notes.py lab/notes --out lab/velocity_table.json` | velocity→dB, dynamic range, monotonicity, **onset (attack latency) ms** |
| `cc_response.json` | the agent measures | level (dB) and brightness (spectral centroid) curve against CC1/CC11 values |
| `vst3_params.json` | the agent extracts | parameter name/range/default of TAL-U-No-62, CHOWTapeModel, ReaPlugs |

## How to render (the agent works it out; constraint: the user's machine)
Option A (recommended): create a temporary project with ReaScript Python → load the SFZ into Sforzando → add a single-note MIDI → get a WAV with `reaper.exe -renderproject`/Render API. Option B: the user batch renders in REAPER by hand, the agent measures. The agent tells the user which option worked; it does not fill in what it could not run with guesses.

## Warning
The measured onset latency is a threshold method (default −40 dBFS); it is used for the "attack compensation" of Rule 30. Write the threshold and method into Volume 6.

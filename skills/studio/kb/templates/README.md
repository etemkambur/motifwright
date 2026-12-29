# templates/ — fixed project template (Phase 0.8)

Two ready templates exist: `base_project.RPP` (ReaPlugs and CHOWTapeModel) and `base_project_v4.RPP` (also Dragonfly Reverb, TDR Nova, TDR Kotelnikov, ValhallaSupermassive). The templates are only routing and effect chains; they load no instruments and contain no notes. Open a copy, not the original file.

`base_project.RPP` and the `tools/build_base_rpp.py` that produces it were written in Phase 0; the second template is produced by `tools/build_base_rpp_v4.py`. All recipes assume the same routing; that is why the template is fixed and versioned.

## What the template must contain
- **Bus structure:** Drums/Perc, Bass (Sub + Mid-Bass separate tracks), Piano bus (separate for the 4 kHz harshness measurement), Strings/Orch, Synth/Pad, FX/EarCandy, Melody bus.
- **Send/Return:** Reverb A (short), Reverb B (long, parametric pre-delay), Parallel Tape (CHOWTapeModel), NY Compression send.
- **Master chain:** ReaEQ (M/S: mono below 140 Hz) → ReaComp (light) → ReaLimit (ceiling −1.0 dB); `measure.py` after render for measurement.
- **Colour code and naming:** track names must be compatible with the `lint_midi.py` range mapping (e.g. "Cello", "Violin", "Piano", "Sub Bass").
- **Gain staging:** all sources aim at an input around −18 dBFS RMS; headroom record per bus.
- **PDC/oversampling/dither** notes.
- **Tempo map field** (for Rule 31) and markers (section starts).

The agent tries to produce it with ReaScript; if the RPP text format is enough, `build_base_rpp.py` writes plain text. Existing user project templates are kept and never overwritten.

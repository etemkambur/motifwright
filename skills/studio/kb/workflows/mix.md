# Mixing and mastering (verify by measuring against `TARGETS.json`)

1. Precondition: the piece's MIDI/arrangement stage is approved. Read `volumes/CILT_04_miks_mastering.md`, `volumes/CILT_06_donanim_haritasi.md` (both in Turkish) and `TARGETS.md`.
2. Use the bus structure of `templates/base_project.RPP` (on a copy); rule 38 (mono below 140 Hz) is applied last.
3. Render → `python tools/measure.py <wav> --bpm <bpm> --ogg`; export the piano bus separately and measure it with `--bus piano_bus`.
4. Make a picture with `python tools/visualize.py <wav> --out <png>`; read the energy curve.
5. Show the results as evidence (PASS/FAIL table). Do not say "done" before fixing a FAIL.
6. Game mode: loop export (`tools/make_loop.py`, wrapped tail) and true peak after OGG.

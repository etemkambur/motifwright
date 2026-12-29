# Volumes — required sections (the knowledge base the agent writes)

The eight volumes are in Turkish only. The `C:\SoundBanks\...` and `C:\Program Files\...` paths are examples from the author's setup; replace them with your own. The measurement tables belong to the author's computer, libraries and pieces; some files they name (`lab/baseline.json`, `renders/own/`) were not published.

File name: `volumes/CILT_0N_<ad>.md`. Each volume should be short and dense (target 400-900 lines); detailed code goes to `recipes/`. Every number carries a reliability tag. No artist/song names.

| Volume | File | Phase | Required sections |
|---|---|---|---|
| 1 | `CILT_01_armoni_motif.md` | 1 | Harmonic dictionary (modal colours, mediant, sus/add, chromatic) · Voice-leading rules and parallel/contrary motion criteria · **Motif DNA record** (rhythm skeleton, interval profile, contour; JSON schema; `motifs/` library) · Transformation operators (inversion, retrograde, augmentation, diminution, sequence, fragmentation) and Python recipes · Pedal/reharmonization |
| 2 | `CILT_02_aranje_ritim.md` | 1 | Rhythm maths (grid, swing, polyrhythm periods, hemiola, metric break) · Form-breaking techniques and tension curve templates · Layer add/remove strategies · Rule ↔ section mapping |
| 3 | `CILT_03_analog_ses.md` | 2 | Analog synthesis recipes (TAL-U-No-62 parameter map) · Tape saturation/wow-flutter (CHOWTapeModel) · Envelope/attack design · Hybrid timbre (organic+synthetic) · Timbral morphing automation |
| 4 | `CILT_04_miks_mastering.md` | 2 | Psychoacoustics (masking, Fletcher-Munson, missing fundamental) · Gain staging and bus structure · Mid/Side, mono compatibility · Reverb depth, pre-delay, ducking · Mastering target chain · **Game integration and loops** (wrap-around tail, loop point, stem/layer export, true peak after OGG, Unity adaptive layers, mobile speaker) |
| 5 | `CILT_05_orkestrasyon_performans.md` | 3 | Instrument ranges and writing rules · String/wind articulation and CC1/CC11 breath curves · Rubato/tempo map writing (REAPER) · Hand micro-timing · Ghost note/velocity shaping · Compensation tables from lab measurements |
| 6 | `CILT_06_donanim_haritasi.md` | 0 | Environment record (two Pythons) · SFZ library map (range, layers, missing samples) · Velocity→dB table · Attack latency (ms) · CC1/CC11 response · VST3 parameter map · base RPP signal chain · Known traps |
| 7 | `CILT_07_melodi_form.md` | 1 | Melodic contour, interval distribution, phrase structures (4+4, 3+3+2, call-response) · Repetition/variation ratio · Expectation-surprise · Measurable melody metrics (contour curve, interval histogram, repetition ratio) · Form templates (2.5-4.5 min linear, loop) |
| 8 | `CILT_08_stil_cesitlilik.md` | 3 | Style profile schema and how to derive it (`styles/`) · Extracting style from a reference card · Variety/similarity check · Portfolio quotas · FAILURE_MODES detectors · Critic rubric |

## Volume writing protocol
1. Write the volume skeleton to disk with headings first.
2. Fill section by section; save after each section.
3. Next to every technique: formula/number (+tag), short why, link to a working recipe (`recipes/…`), "when it goes wrong".
4. Every volume needs a **Bibliography** section with ≥ 5 unique URLs (`RESEARCH_PROTOCOL.md` quotas) and an "observation in real music" section (from the listening package).
5. Leave no `<!-- DOLDUR` (fill-in) remnants (the checking script is not in this release; look by hand).

Measurement files the volumes name but that you cannot find here (`lab/*.json`, `renders/own/`, `verify_phase.py`) were not published.

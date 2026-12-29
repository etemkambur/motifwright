# AI composer failure catalogue (to avoid and to measure)

Each entry: symptom → cause → measurement/detector. `director.py portfolio`, `lint_midi.py`, `measure.py` and `similarity.py` check most of these.

| # | Symptom | Detector / check |
|---|---|---|
| 1 | Every piece starts with piano | `director.py portfolio`: opening instrument ≥ 40% → warning |
| 2 | Always a 4-chord loop | `analyze_reference.py`: `akor_sayisi_farkli` ≤ 4 in every piece → warning |
| 3 | Every cadence over-resolved | Use of rules 25/40; distribution of final chord class |
| 4 | Flat velocity | `lint_midi.py`: FLAT_VELOCITY |
| 5 | Constant density | `measure.py`: `energy_curve_range_db` < 8 dB → warning; intent tension curve max−min < 5 |
| 6 | Always the same keys / tempo | Portfolio quota: same key ≤ 3; tempo ±3 BPM + same key warning |
| 7 | Full grid, no human | `lint_midi.py --stage humanized`: TOO_QUANTIZED |
| 8 | Arrangement cliché (everything changes on multiples of 8) | Structure boundaries (`yapi_sinirlari_vurus`) with a share of 8/16 multiples > 90% → warning |
| 9 | Rule bloat (12 rules on every piece) | director: 4-6 primary rules; `usage` report |
| 10 | Homogeneous pieces | `similarity.py`: ≥ 3 of 5 criteria |
| 11 | Fake variety (only instruments change, form stays) | Same pattern of the form map (section lengths) across the portfolio → critic check |
| 12 | Melody wanders in a fixed range, flat contour | Volume 7 contour/interval histogram criteria |
| 13 | Mix: bass mud, harsh highs | `measure.py` band percentages + piano bus 4 kHz |
| 14 | Click/gap at the loop seam | Phase 2 loop test tool (`make_loop.py`): wrap-around correlation |
| 15 | Invented precision (number without source) | Mandatory reliability tag |
| 16 | Consecutive timbre repetition & narrow palette (consecutive pieces come out with the same opening instrument and a line-up overlapping 50%+) | `director.py portfolio`: consecutive same opening instrument → ERROR; consecutive line-up Jaccard > 0.50 → ERROR/WARN; `similarity.py` palette overlap |
| 17 | Unbroken pad wall & breathless lead (one instrument runs without stopping for 65%+ of the duration, or a synth pad flows like a wall for 85%+) | `lint_midi.py --max-lead-activity 0.65` (`LEAD_OVERUSE`) + `REPETITIVE_LOOP` (>16 bars of identical loop); `measure.py --pad-stem` (`PAD_WALL` > 85%) |
| 18 | Monotone tempo & meter clustering (consecutive pieces stay both at close BPM `|ΔBPM| <= 6` and in the same meter) | `director.py portfolio`: consecutive `|ΔBPM| <= 6` + same meter → ERROR/WARN; `similarity.py` tempo+meter closeness |

If you see a new failure, add a row here and write a detector if you can.

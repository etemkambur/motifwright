# Conventions

## Reliability tag (required for every number)
| Tag | Meaning | How it gets upgraded |
|---|---|---|
| `sezgisel` | Heuristic: a starting range, an experience-based guess | Lab/render measurement → `ölçüldü` |
| `teorik` | Theoretical: derived from acoustics/music theory (formula shown) | If a measurement confirms it, `ölçüldü` |
| `ölçüldü` | Measured on the author's computer, with that sample library/plugin (tool and date stated) | — |

The agent states the tag when it uses a number. No untagged number is written.

## Zero imitation policy
No artist, band, song, producer or game name appears in the knowledge base, code, commit messages or intent/NOTES files. References enter only as `analyze_reference.py` cards.

## File conventions
- UTF-8, `pathlib`, LF line endings.
- Volume files: `volumes/CILT_0N_<ad>.md`. Each volume contains the required sections listed in `volumes/README.md`.
- Rule card: `RULES/rule_NN.yaml`. State flow: `iskelet` (skeleton) → `taslak` (draft) → `test_edildi` (tested) → `onaylandi` (approved).
- Recipes: `recipes/rule_NN.py` — runs on its own (`python recipes/rule_NN.py --seed 1`), writes a small demo MIDI/RPP under `recipes/out/`, and if it is MIDI it passes `lint_midi.py`. The card's `c_reaper_recete` section is a summary of this code plus REAPER/plugin parameters.
- Randomness: always `random.Random(seed)`. The global `random` is forbidden.
- Track folder: `renders/<parca_id>/` → `NOTES.md`, a copy of the intent, MIDI, WAV, `*_card.json`, `*_view.png`.

`research_notes/` holds short raw research notes (in your own words, with source URLs); it is a cache so research is not repeated.

## Definition of a complete card
For a card to become `taslak`: all 6 sections (a_etki, b_teori, c_reaper_recete, d_yasak, e_kaynaklar, f_gorsel_kanit) are filled, ≥ 3 unique URLs, `loop_modu` is set, the reliability of parameters is recorded, the recipe file exists. For `test_edildi` the acceptance test must have been run on a demo output and the result written into the card. For `onaylandi` the user must have listened.

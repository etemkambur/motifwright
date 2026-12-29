# Composing (brief → intent → sketches → approval → full piece)

Input: the user's brief (feeling, use/mode, length, style if any) and an output folder. If the brief is incomplete, ask ONE question. If no folder is named, output goes to `renders/<parca_id>/`. All commands run from the `kb/` folder; on Windows use `py -3` if `python` is missing.

## 1. Preparation
- Pick a fitting style profile from `styles/` (if none fits, derive a new one from `styles/_TEMPLATE.yaml`).
- Read `TASTE.md` and `FAILURE_MODES.md`.
- Draw a constraint card from `CONSTRAINTS.md` with the seed.

## 2. Intent file
Copy `intents/_TEMPLATE.json` to `intents/<parca_id>.json` and fill it: tension curve, form, harmony plan, motif(s), line-up. Do not pick rules yet.

| Field | Meaning |
|---|---|
| `parca_id` | piece id (same as the file name) |
| `mod` | `oyun` (game, loop) / `album` (linear) / `genel` (general) |
| `seed` | integer; the same seed gives the same MIDI |
| `brief` | feeling, use, length (seconds) |
| `global` | `tempo_bpm`, `olcu` (meter), `tonalite` (key, e.g. `C minor`), `loop` (`gerekli` = needed, `dikis_plani` = seam plan), `kisitlama_karti` (constraint card) |
| `gerilim_egrisi` | tension curve, per section: `bolum`, `olcu_baslangic` (first bar), `olcu_bitis` (last bar), `gerilim` (0-10) |
| `motifler` | motifs: `ritim_iskeleti` (beats), `aralik_profili` (semitones), `operatorler` |
| `armoni_plani` | harmony plan: `akorlar` (chords) per section |
| `kadro` | line-up: `iz` (track), `enstruman`, `rol` (`melodi`, `bas`, `armoni`) |
| `kurallar` | rules: `kural` (number), `rol` (`birincil` primary / `ikincil` secondary), `bolumler`, `kapsam` (`ikisi` both / `lineer` linear only), `gerekce` (reason), `parca_ozel` |

The compiler makes exactly three tracks: melody, chords (`rol: armoni`; otherwise `Strings`) and bass. Other line-up entries do not reach the MIDI. It silently treats an unknown chord quality as major; check the `midi_view.py` output. It repeats one motif with small changes and keeps chords between MIDI 57 and 84, so low strings are not possible: the result is a sketch, not a finished theme. The theme, counter-melody and further tracks are written in step 6.

## 3. Choosing rules
Read `RULES/INDEX.md`; pick 4-6 primary rules + 1 piece-specific rule (`parca_ozel: true`); open only their cards (`RULES/rule_NN.yaml`). Write them into the intent with reasons. Check the clashes in `RULES/CONFLICTS.md`.

**The compiler does not apply the rules by itself.** Selected rules are validated and recorded; they show up in the `kanca_bekleyen` (waiting for a hook) list in the output. You apply the recipe on each rule's card: by changing the harmony plan, the motif, the tension curve, the MIDI or the REAPER project. Tell the user about any rule you could not apply.

## 4. Validation
```bash
python tools/director.py validate intents/<parca_id>.json
python tools/director.py portfolio
```
Fix until it passes without errors. `portfolio` checks variety against the other pieces; with your first piece it has nothing to compare (needs at least 2 intent files).

## 5. Sketches and approval gate
Make 3-5 short sketches (copies of the intent with a short tension curve) and lint each. Make them differ in motif, harmony plan or tension curve: another `--seed` alone changes only the note velocities, the pitches and rhythm stay the same.
```bash
python tools/intent_to_midi.py intents/<parca_id>.json --out renders/<parca_id>/sketch_1.mid
python tools/lint_midi.py renders/<parca_id>/sketch_1.mid --key "C minor"
```
Put the piece's key in `--key`. STOP. Show the sketches to the user and ask for a choice. Add the choice/rejections with reasons to `TASTE.md`. If the user says explicitly that they want no sketches, the gate moves to the first version of the full piece; it does not disappear.

## 6. Full piece
```bash
python tools/intent_to_midi.py intents/<parca_id>.json --out renders/<parca_id>/<parca_id>.mid
python tools/lint_midi.py renders/<parca_id>/<parca_id>.mid --key "C minor"
python tools/midi_view.py renders/<parca_id>/<parca_id>.mid
python tools/melody_metrics.py renders/<parca_id>/<parca_id>.mid
python tools/humanize.py renders/<parca_id>/<parca_id>.mid --out renders/<parca_id>/<parca_id>_h.mid --seed 1001 --no-attack-comp
python tools/lint_midi.py renders/<parca_id>/<parca_id>_h.mid --key "C minor" --stage humanized
```
Read the `midi_view.py` output and review your own MIDI. Before the harmony gets dense, check that the skeleton of melody + bass + basic chords carries the feeling on its own. By default lint allows `Melody`/`Lead` tracks up to MIDI 79 (G5); if the style or the piece wants another ceiling give `--melody-ceiling` (0 = off). The ceiling and lead-activity checks see only tracks with `Melody` or `Lead` in the name; name the leading track that way.

**Write the real theme.** The compiled file is a skeleton. For a theme with a shape, a counter-melody, low strings, an accompaniment pattern or more than three tracks, write the notes yourself in `renders/<parca_id>/<parca_id>_nota.json`, following the intent (same key, sections, harmony, tension) and the recipes on the rule cards:
```json
{"tempo": 84, "meter": "3/4", "tracks": [
  {"name": "Piano Melody", "velocity": 60, "notes": "A4:1 D5:2 | C5:1.5 Bb4:.5 A4:1 | v=70 G4:2 -:1"},
  {"name": "Strings", "velocity": 42, "notes": "D4+F4+A4:3 | % | ~:3", "expression": [[1, 50], [3, 90]]}]}
```
```bash
python tools/nota_yaz.py renders/<parca_id>/<parca_id>_nota.json --out renders/<parca_id>/<parca_id>_v2.mid
```
`python tools/nota_yaz.py --help` explains the notation (`-` rest, `~` hold, `%` repeat the bar, `+` chord, `@80` velocity, `pedal`); `intents/_ORNEK_NOTA.json` is a full 60-second example. It stops at a bar with the wrong length and names it. It has one tempo and one meter per piece. Then run lint, `midi_view.py`, `melody_metrics.py` and `humanize.py` on the `_v2` file: that one is the deliverable, the compiled file stays as the skeleton to compare with. `lint_midi.py ... --clash` lists half-step clashes between the melody and the other tracks; it cannot tell a wanted tension from a mistake, and it does not check the harmony plan, so compare the strong beats yourself too.

**Humanising.** By default `humanize.py` moves strings and some other instruments earlier, to make up for the slow attack of the author's sample libraries (strings about 130 ms). `--no-attack-comp` switches that off: use it when you deliver MIDI or work with other sounds. For a loop always add `--loop-safe`.

## 7. Template and render (REAPER is optional)
Without REAPER the work ends here: the deliverable is MIDI; say so. With REAPER, choose a template: `templates/base_project.RPP` (ReaPlugs + CHOWTapeModel; few plugins) or `templates/base_project_v4.RPP` (warm/acoustic; also needs Dragonfly, TDR, ValhallaSupermassive). Put a copy of the template under `renders/<parca_id>/`. There is no tool that places the MIDI into the project: if you can control REAPER, import it and load the instruments yourself, otherwise ask the user. After the render:
```bash
python tools/listen.py renders/<parca_id>/<parca_id>.wav --bpm 92 --out renders/<parca_id>/
python tools/similarity.py renders/a/a_card.json renders/b/b_card.json
```
Read the measurement, the card and the PNG (the PNG visually). Give the similarity check the card files to compare one by one.

## 8. Delivery
Write `NOTES.md` in the piece folder: which rules (which were really applied), seed, parameters, measurement results, remaining risks. Leave the result ready for `workflows/critique.md`. The user's ear makes the musical decision.

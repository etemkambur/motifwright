# recipes/ — working recipe drafts

One `rule_NN.py` per rule. Standard:
- `python recipes/rule_NN.py --seed 1` → produces `recipes/out/rule_NN_seed1.mid` (or `.rpp`/ReaScript).
- Recipes that produce MIDI use `tools/midiio.py` and pass `tools/lint_midi.py` without errors.
- At the top of the file: rule number, short description, parameters (with reliability tags), acceptance test summary.
- Randomness only via `random.Random(seed)`.
- Commands are run from the `kb/` folder. Recipes are demos: they produce their own short MIDI and do not change your piece.
- The card's `bolumler.c_reaper_recete` is a summary of this code plus REAPER/plugin parameters.

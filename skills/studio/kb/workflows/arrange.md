# Arrangement (apply or change only the arrangement rules)

1. Read the `intents/<parca_id>.json` in question; do NOT TOUCH the harmony/melody layers.
2. `RULES/INDEX.md` + only the cards of the rules that will change. Check the clashes in `RULES/CONFLICTS.md`.
3. Write the rule changes into the intent, pass `director.py validate`.
4. Make new MIDI → apply the rules' recipes (the compiler does not apply them by itself) → `lint_midi.py` → a 20-30 s slice → wait for the user's approval.
5. Add the reason for the change to `NOTES.md` in the piece folder.

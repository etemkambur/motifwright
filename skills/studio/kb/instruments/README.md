# instruments/ — instrument cards

Each phase also researches instruments: besides the rule cards it fills that phase's instrument cards.
≥ 2 unique sources per card; the `e_banka_ve_lab` section rests on Phase 0 lab data (`lab/*.json`).
If `aralik_pratik` is numeric and `anahtar_kelimeler` is filled, `tools/lint_midi.py` uses it instead of its built-in range table — as the agent learns, the linter gets stricter.

**Paths in the cards are examples.** `C:\SoundBanks\...` and `C:\Program Files\...` are where the author keeps free sound libraries and plugins; replace them with your own paths. Libraries named in the cards: Sonatina Symphonic Orchestra (SSO), Virtual Playing Orchestra 3 (VPO3), VSCO 2 Community Edition, jRhodes3d, Upright Piano KW, FSS Steel String Guitar, Spanish Classical Guitar, EGuitarFSBS, FingerBassYR, Glass, Ocarina, Ukulele, Swirly Drums, Big Little Bass, Osiris Piano, Mikor Piano Felt. The libraries are not in this repository; check each one's licence yourself.

The cards (`*.yaml`) are in Turkish only. Some measurement files they name (such as `lab/sfz_*.json`) were not published.

| Phase | Instruments |
|---|---|
| 1 | piano, harp, marimba/mallet, flute, oboe, clarinet, violin, synth lead |
| 2 | double bass, pizzicato, timpani, percussion, sub sine, analog pad (TAL-U-No-62), bassoon, tuba |
| 3 | viola, cello, horn, trumpet, trombone, choir, string ensemble writing |

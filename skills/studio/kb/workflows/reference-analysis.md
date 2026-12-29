# Reference analysis (turn audio into an anonymous feature card, zero imitation)

1. Get the audio file and (optionally) an abstract label from the user. Do NOT ASK for or write artist/song names.
2. `python tools/analyze_reference.py <file> --out reference_cards/ref_<NNN>.json --label "<abstract label>"`
3. Summarise the card: tempo, key, chord loop, band distribution, energy curve, structure boundaries. These are automatic estimates; say so when unsure.
4. If the user wants, derive a new `styles/<ad>.yaml` style profile from the cards (no names, numbers).

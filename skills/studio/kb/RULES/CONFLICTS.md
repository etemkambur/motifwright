# Rule interaction matrix

Types: **hard** = cannot be used together in the same section / one wins · **budget** = shared budget (a limit on the total per piece) · **scope** = scope limit (which bus/band) · **soft** = a reason is required if written together · **ref** = must be consistent

| A | B | Type | Note |
|---|---|---|---|
| 1 | 29 | soft | Metric break + stutter in the same section = unreadable rhythm |
| 1 | 30 | soft | The ostinato structure may dissolve with drift; do not apply drift on the bass/kick lock |
| 2 | 7 | soft | 7 is macro form, 2 is a technique: if used together, 2 only just before 7 |
| 3 | 19 | ref | 19 is the frequency-spectrum application of 3; together they must be consistent |
| 4 | 19 | scope | ±cent detune is forbidden on the sub layer (phase hits) |
| 4 | 27 | soft | Canonic clarity breaks on detuned layers |
| 5 | 33 | soft | Parallel saturation swells the resonance further; lower the send level |
| 8 | 31 | soft | Combined with a tempo-map curve in the same section, 'perceived' and 'real' tempo get mixed |
| 9 | 16 | soft | Call-and-response + counter-melody in the same line-up becomes needlessly busy |
| 10 | 34 | soft | In the same section as spectral hand-over: choose one |
| 11 | 22 | soft | 11 = subtraction at the CLIMAX; 22 = gradual stripping in the OUTRO. They do not replace each other |
| 14 | 15 | budget | 14 + 15 draw from the same 'expectation deception' budget: total per piece ≤ 2 |
| 16 | 26 | soft | Very busy in the same line-up as 26 |
| 17 | 38 | hard | 17 never widens below 140 Hz; in a conflict with 38, 38 wins |
| 21 | 36 | scope | The 4 kHz harshness target on the piano bus does not apply to this rule; only on the relevant bus |
| 23 | 29 | soft | In the same section as 29 the rhythm becomes unreadable |
| 25 | 40 | soft | With 40 the ending may stay too 'in the air'; leave a hint of resolution in both |
| 37 | 39 | soft | If used with ducking, keep the pre-delay fixed |

## Order rules (order of applying recipes)
1. **Rule 30**: first string/instrument attack compensation (Volume 6 lab measurement), THEN the laid-back shift.
2. **Rule 5**: filter Q automation and gain compensation are written at the same time.
3. **Rule 38** is always last: the mono lock below 140 Hz is applied after all other stereo rules (17, 13, 36) and overrides them.
4. **Rule 32**: not applied if there is no SFZ velocity→dB table.
5. **Rule 40**: not applied if there is no motif DNA record.

## Budgets per piece
- Rules 14 + 15 total ≤ 2
- Rule 2 ≤ 2, Rule 7 ≤ 2 (same detail: tie 2 to just before 7)
- Rule 29 ≤ 1 per 8-16 bars
- Number of primary rules: 4-6 per piece; at least 1 rule 'specific to that piece' (see TRACK_BRIEFS/_TEMPLATE.yaml)

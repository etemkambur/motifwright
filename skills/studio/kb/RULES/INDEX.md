# Rule index (the agent reads this FIRST, then opens only the 4-6 cards it needs)

Reliability: card parameters start as `sezgisel` (heuristic); a lab/render measurement turns them into `ölçüldü` (measured).
Status: **40/40 cards are `test_edildi` (tested)**: Phase 0 pilot (Rule 38) + Phase 1 (22 rules) + Phase 2 (13 rules) + Phase 3 (4 rules).

The cards themselves (`RULES/rule_NN.yaml`) are written in Turkish; the titles and meanings below are the English summary. Category and tag values are the identifiers used inside the cards. The same is true of `styles/*.yaml`, `instruments/*.yaml` and `volumes/*.md`: Turkish only.

| # | Rule | Meaning | Phase | Volume | Category | Tags | Conflicts |
|---|---|---|---|---|---|---|---|
| 1 | Hypnotic ostinato with an unexpected time stutter | A steady ostinato lulls the ear, then a brief stutter jolts it. | Phase 1 | 2 | `ritim` | `ritim`, `doku`, `glitch` | 29, 30 |
| 2 | Pre-drop vacuum | Everything, reverb tails included, cuts out one or two beats before the climax. | Phase 1 | 2 | `form` | `dinamik`, `gecis`, `teknik` | 7 |
| 3 | Heavy sub-bass against a fragile top melody | A huge low foundation and a thin high melody with an empty space between them. | Phase 1 | 2 | `doku` | `bas`, `melodi`, `kontrast` | 19 |
| 4 | Tape grit and organic pitch drift | Wow, flutter and tape noise break the sterile pitch of samples and synths. | Phase 2 | 3 | `ses_tasarimi` | `analog`, `perde`, `bant` | 19, 27 |
| 5 | Resonant low-pass filter sweeps | A dark harmonic bed opens over 16–32 bars and builds tension. | Phase 2 | 3 | `ses_tasarimi` | `filtre`, `otomasyon`, `gerilim` | 33 |
| 6 | Syncopated off-beat groove and negative rhythm | A hit lands half a beat early and the expected downbeat stays silent. | Phase 1 | 2 | `ritim` | `ritim`, `senkop`, `groove` | - |
| 7 | Dramatic dynamic cliffs | A whisper-quiet thin section is followed by the full line-up at once. | Phase 1 | 2 | `form` | `dinamik`, `makro_form`, `doruk` | 2 |
| 8 | Half-time break | The snare moves to beat 3 only, so the music feels half as fast at the same BPM. | Phase 1 | 2 | `ritim` | `ritim`, `form`, `half_time` | 31 |
| 9 | Call and response between instruments | Two instruments or groups pass one phrase back and forth. | Phase 1 | 2 | `melodi` | `melodi`, `dialog`, `doku` | 16 |
| 10 | Octave and tessitura shift | The same motif moves an octave to change warmth and energy. | Phase 1 | 1 | `melodi` | `melodi`, `enerji`, `register` | 34 |
| 11 | Subtraction and negative space | At the climax the layers drop out, leaving a bare melody and heavy sub-bass. | Phase 1 | 2 | `form` | `form`, `doruk`, `bosluk` | 22 |
| 12 | Reversed transitions | A reversed reverb tail sucks the listener into the next section. | Phase 1 | 2 | `doku` | `gecis`, `reverse`, `reverb` | - |
| 13 | Micro-textures and ghost layers | Very quiet sparse details add depth without taking attention. | Phase 2 | 3 | `doku` | `detay`, `stereo`, `ear_candy` | - |
| 14 | Multi-curtain dramatic arc | A false finale, a dip, then the motif returns in a new mode. | Phase 1 | 2 | `form` | `form`, `aldatma`, `modulasyon` | 15 |
| 15 | False start and contrast opening | A small narrow solo opening, then the full spectrum within a bar or two. | Phase 1 | 2 | `form` | `form`, `aldatma`, `acilis` | 14 |
| 16 | Polyphonic counter-melody | A second independent melody answers in the gaps of the main one. | Phase 1 | 7 | `melodi` | `melodi`, `polifoni`, `doku` | 9, 26 |
| 17 | Dynamic width narrowing and widening | The stereo image narrows before the climax and opens at it. | Phase 2 | 4 | `miks` | `stereo`, `gecis`, `miks` | 38 |
| 18 | Real-time timbre morphing | One sustained surface changes colour without changing notes. | Phase 2 | 3 | `ses_tasarimi` | `tini`, `otomasyon`, `sentez` | - |
| 19 | Shadow bass layering | A clean sub plus an audible upper bass layer for small speakers. | Phase 2 | 3 | `ses_tasarimi` | `bas`, `katman`, `spektrum` | 3, 4 |
| 20 | Recolouring harmony over a pedal bass and fixed motif | Bass and motif stay put while the chords in between change colour. | Phase 1 | 1 | `armoni` | `armoni`, `pedal`, `reharmonization` | - |
| 21 | Organic-synthetic texture collision | A warm acoustic sound stands next to a precise analog synth. | Phase 2 | 3 | `doku` | `doku`, `analog`, `kontrast` | 36 |
| 22 | Gradual layer stripping | Instruments leave one group every 4 bars instead of a fade-out. | Phase 1 | 2 | `form` | `form`, `kapanis`, `outro` | 11 |
| 23 | Polyrhythm and polymeter collision | Loops of different lengths slide past each other. | Phase 1 | 2 | `ritim` | `ritim`, `poliritim`, `metre` | 29 |
| 24 | Chromatic mediant shifts | A jump to a distant chord held together by a common tone. | Phase 1 | 1 | `armoni` | `armoni`, `medyant`, `renk` | - |
| 25 | Unresolved suspended harmony | The section ends on a sus or added-colour chord instead of V→I. | Phase 1 | 1 | `armoni` | `armoni`, `gerilim`, `kapanis` | 40 |
| 26 | Heterophonic melody layering | One part sings the melody plainly while another ornaments it faster. | Phase 1 | 7 | `melodi` | `melodi`, `doku`, `sus` | 16 |
| 27 | Canonic delayed pursuit | A second instrument enters with the same line 1 or 2 bars later. | Phase 1 | 7 | `melodi` | `melodi`, `kanon`, `polifoni` | 4 |
| 28 | Contrary melodic motion | Melody and bass move in opposite directions. | Phase 1 | 7 | `armoni` | `armoni`, `melodi`, `voice_leading` | - |
| 29 | One-bar metric break | A single 3/4 or 5/4 bar interrupts a settled 4/4. | Phase 1 | 2 | `ritim` | `ritim`, `metre`, `kirilma` | 1, 23 |
| 30 | Unquantized drunken micro-timing | Some parts play slightly behind the bass and kick pulse. | Phase 3 | 5 | `performans` | `performans`, `zamanlama`, `insan` | 1 |
| 31 | Tempo map acceleration curves | Smooth accelerando and ritardando between sections. | Phase 3 | 5 | `performans` | `performans`, `tempo`, `rubato` | 8 |
| 32 | Ghost notes and displaced dynamic accents | Strong accents against almost whispered notes. | Phase 3 | 5 | `performans` | `performans`, `dinamik`, `velocity` | - |
| 33 | Parallel tape saturation and crush | A crushed copy adds weight while the dry signal keeps its punch. | Phase 2 | 4 | `miks` | `miks`, `doygunluk`, `paralel` | 5 |
| 34 | Spectral hand-over | The same material passes to another instrument to refresh the colour. | Phase 2 | 3 | `doku` | `doku`, `spektrum`, `orkestrasyon` | 10 |
| 35 | Transient attack shaping contrast | A slow-swelling layer against a sharp one, so neither masks the other. | Phase 2 | 3 | `ses_tasarimi` | `atak`, `zarf`, `kontrast` | - |
| 36 | Harmonic overtone enrichment | Added harmonics make a pure sub-bass audible on small speakers. | Phase 2 | 4 | `miks` | `miks`, `harmonik`, `kucuk_hoparlor` | 21 |
| 37 | Depth staging with pre-delay | Different pre-delays place parts near or far. | Phase 2 | 4 | `miks` | `miks`, `reverb`, `derinlik` | 39 |
| 38 | Mid/Side EQ low-end cleanup | Side energy below the low crossover is removed. | Phase 0 (pilot) | 4 | `miks` | `miks`, `stereo`, `mono`, `PILOT` | 17 |
| 39 | Dynamic reverb ducking | The reverb dips while the melody plays and blooms in the gaps. | Phase 2 | 4 | `miks` | `miks`, `reverb`, `dinamik` | 37 |
| 40 | Lingering resolution ending (+ the `K40-v2` harmonic/timbre signature) | After the climax only a slow fragile echo of the leitmotif remains. | Phase 3 | 5 | `form` | `form`, `kapanis`, `leitmotif`, `armonik_imza` | 25 |

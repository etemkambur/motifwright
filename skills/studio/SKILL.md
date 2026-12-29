---
name: studio
description: "Use when the user wants to compose music with an AI agent, for a game, film, video or album: compose a track, write a soundtrack or loop, make MIDI from a brief, arrange, mix or master a piece, analyse a reference track, critique this track, save my taste. A virtual composer: brief to intent JSON to MIDI to rule checks to an optional REAPER project, with 40 rule cards, instrument cards, style profiles and Python tools. Also for errors from director.py, lint_midi.py or measure.py. Turkish: müzik yap, parça bestele, oyun müziği, film müziği, soundtrack, loop, aranje, miks, mastering, referans analizi, parçayı eleştir, zevkimi kaydet, REAPER."
---

# Motifwright studio (virtual composer)

> **Language:** reply in the language the user writes in. If that is Turkish, read [SKILL.tr.md](SKILL.tr.md) and `references/tr/` instead (same content) and stop here.

The agent does not start with notes. It writes a brief, then an intent JSON; a deterministic tool turns that into a MIDI skeleton; the agent then writes the real theme and parts with `nota_yaz.py`; other tools check them; the user decides.

## Read first
1. `references/composer-rules.md` (mandatory in every music session).
2. Then only the workflow you need in `kb/workflows/`:

| Request | Workflow |
|---|---|
| Compose a track | `kb/workflows/compose.md` |
| Critique this track | `kb/workflows/critique.md` (fresh chat) |
| Save my taste | `kb/workflows/save-taste.md` |
| Arrangement only | `kb/workflows/arrange.md` |
| Mix and master | `kb/workflows/mix.md` |
| Analyse a reference audio | `kb/workflows/reference-analysis.md` |

## Requirements
- Python 3.10+. On Windows use `py -3` if `python` is missing.
- Packages: `pip install -r kb/requirements.txt` (numpy, scipy, pyyaml, librosa, matplotlib, soundfile). Composing and checking MIDI needs only the standard library; the packages are for audio measurement, pictures and instrument cards.
- REAPER is optional and only needed for sound. **Without REAPER the result is MIDI.** `ffmpeg` is optional; `--ogg` uses it if it is on PATH and `soundfile` otherwise.
- Run every command from the `kb/` folder with relative paths.

## Quick check
```bash
cd kb
python tools/director.py validate intents/_TEMPLATE.json
python tools/intent_to_midi.py intents/_TEMPLATE.json --out renders/demo/demo.mid
python tools/lint_midi.py renders/demo/demo.mid --key "C minor"
python tools/humanize.py renders/demo/demo.mid --out renders/demo/demo_h.mid --seed 1001
python tools/midi_view.py renders/demo/demo_h.mid
```
Expected: no errors (lint may print `REPETITIVE_LOOP` warnings for this short template).

## Knowledge base (`kb/`)
| Path | Content |
|---|---|
| `RULES/INDEX.md` | 40 arrangement rules with English titles; open only 4-6 cards (`RULES/rule_NN.yaml`) |
| `RULES/CONFLICTS.md` | which rules clash |
| `instruments/` | 36 instrument cards |
| `styles/` | style profiles and `_TEMPLATE.yaml` |
| `volumes/` | eight long knowledge volumes |
| `motifs/`, `recipes/` | motif library, demo scripts per rule |
| `CONSTRAINTS.md`, `FAILURE_MODES.md` | constraint cards, known AI composer failures |
| `TARGETS.md`, `TARGETS.json` | loudness and mix targets |
| `templates/` | two REAPER templates |
| `TASTE.md` | the user's likes, dislikes, decisions (starts empty) |

Turkish only: the rule cards (`RULES/*.yaml`), `volumes/*.md`, `instruments/*.yaml`, `styles/*.yaml`, intent field names and most tool messages. Translate for the user as needed. Turkish versions of the other documents are in the `tr/` folders.

## Sound libraries and plugins (only for sound)
Paths such as `C:\SoundBanks\...` and `C:\Program Files\...` in the cards and volumes are **examples of where the author keeps free sound libraries and plugins**. Replace them with your own.
- Libraries: Sonatina Symphonic Orchestra (SSO), Virtual Playing Orchestra 3 (VPO3), VSCO 2 Community Edition, jRhodes3d, Upright Piano KW, FSS Steel String Guitar, Spanish Classical Guitar, EGuitarFSBS, FingerBassYR, Glass, Ocarina, Ukulele, Swirly Drums, Big Little Bass, Osiris Piano, Mikor Piano Felt. None is included; check each licence.
- Plugins: Sforzando (SFZ player), TAL-U-No-62, CHOWTapeModel, Dragonfly Reverb, ValhallaSupermassive, TDR Nova, TDR Kotelnikov, REAPER's ReaPlugs.

## Honest status
- The tools have unit tests (`python -B -m unittest discover -s tools/tests`). MIDI output is checked by rules. **Musical quality is not guaranteed; the user's ear decides.**
- The compiler makes a basic three-track skeleton (melody, chords, bass); by itself it sounds like an exercise. Theme, counter-melody and more tracks are written by the agent (`tools/nota_yaz.py`). The compiler does **not** apply the selected rules by itself; the agent applies them from the cards.
- No tool puts the MIDI into the REAPER project or loads instruments.
- Measured numbers come from the author's computer and pieces. Some files the cards mention (`lab/sfz_*.json`, `lab/baseline.json`, `renders/own/`) are not included.

## Script messages
| Turkish output | Meaning |
|---|---|
| `HATA` / `UYARI` | error / warning |
| `ÖZET: N hata, M uyarı` | summary: N errors, M warnings |
| `Zorunlu alan yok: X` | required field X is missing |
| `Birincil kural sayısı 4-6 olmalı` | there must be 4-6 primary rules |
| `En az bir kural 'parca_ozel: true' işaretli olmalı` | at least one rule must be marked piece-specific |
| `gerekçe boş` | the rule has no reason |
| `loop gerekli ama global.loop.dikis_plani yok` | a loop is required but the seam plan is missing |
| `director.validate başarısız` | validation failed, no MIDI was made |
| `MIDI yazıldı` ... `uygulanan=[]`, `kanca_bekleyen=[...]` | MIDI written; rules applied: none; rules waiting to be applied by you |
| `İnsanlaştırılmış MIDI yazıldı` | humanised MIDI written |
| `Portföy denetimi için en az 2 niyet dosyası gerekli` | the portfolio check needs at least 2 intent files |
| `Çıktılar:` | outputs are in |
| `NOT: adında Melody/Lead geçen iz yok` | no track has Melody/Lead in its name, so the ceiling and lead checks were skipped |

Codes of `lint_midi.py` and `melody_metrics.py`:
| Code | Meaning |
|---|---|
| `EMPTY` | the file has no notes |
| `RANGE` | notes outside the instrument's range |
| `OUT_OF_KEY` | too many notes outside the key |
| `MELODY_CEILING` | the melody goes above the allowed note |
| `LEAD_OVERUSE` | the lead plays more than 65% of the time (an error with `--strict`) |
| `PIANO_SPAN` | one hand cannot reach the chord |
| `REPETITIVE_LOOP` | the same pattern repeats exactly for too many bars |
| `FAST_REPEAT` | the same note repeats too fast for a sample library |
| `PARALLEL` | parallel fifths (with `--strict` also octaves) between two tracks |
| `LEAPS`, `DISJUNCT_LINE` | too many large jumps in a line |
| `LOW_MUD` | too many notes close together in the low register |
| `CLASH` | with `--clash`: a melody note is a half step away from a note in another track (information only) |
| `FLAT_VELOCITY` | almost all notes are equally loud |
| `TOO_QUANTIZED` | everything sits exactly on the grid although the stage is `humanized` |


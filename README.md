# Motifwright — a virtual composer for AI agents

**English** · [Türkçe](README.tr.md)

Skills and tools that let an AI agent write instrumental music as **MIDI**, step by step and with checks, instead of guessing notes: brief → intent file → MIDI → rule checks → human feel → critique.

> **Early version.** The tools work and are tested, but good notes on paper do not guarantee music that moves you. Expect sketches you develop further, not finished tracks. Your ear decides.

## Listen
<img src="images/from-8-bit-to-orchestra.jpg" width="360" alt="From 8-Bit to Orchestra">

**"From 8-Bit to Orchestra"**: one piece, four sounds. An AI agent wrote it with the tools in this repository. All four recordings play the same 788 notes at the same loudness; only the sound changes.

| | Sound | Listen |
|---|---|---|
| 1 | **Plain Python**: 8-bit style waves, calculated in code | [▶ 0:48](https://etemkambur.github.io/motifwright/demo/1_python.mp3) |
| 2 | **SuperCollider**: a synthesizer orchestra | [▶ 0:50](https://etemkambur.github.io/motifwright/demo/2_supercollider.mp3) |
| 3 | **MuseScore Studio**: its built-in instruments | [▶ 0:52](https://etemkambur.github.io/motifwright/demo/3_musescore.mp3) |
| 4 | **REAPER**: recordings of real instruments, no effects | [▶ 0:53](https://etemkambur.github.io/motifwright/demo/4_reaper.mp3) |

**What the skill does and does not do here:** it produces the notes (a MIDI file). The sounds were made afterwards, with separate scripts written for this demo; they are not part of the plugin.

<sub>Sound sources: 2 made with SuperCollider 3.14.1. 3 rendered with MuseScore Studio 4.7.8 and its MS Basic soundfont (MIT; S. Christian Collins, Michael Cowgill, Frank Wen, Ethan Winer, Michael Schorsch). 4 rendered in REAPER with Plogue sforzando and VSCO 2 Community Edition samples (CC0 1.0).</sub>

## Albums
Three short albums made with these tools: fifteen pieces, each in four sounds with the same notes. **[Listen on the album page](https://etemkambur.github.io/motifwright/)**

| <img src="images/almost-human.jpg" width="236" alt="Almost Human"> | <img src="images/one-last-job.jpg" width="236" alt="One Last Job"> | <img src="images/never-released.jpg" width="236" alt="Never Released"> |
|---|---|---|
| **Almost Human**<br>A machine learns to feel, one piece at a time. | **One Last Job**<br>A crew that wants to retire takes one more job. | **Never Released**<br>Music for a game that does not exist. |

Lossless WAV files are under [Releases](https://github.com/etemkambur/motifwright/releases). The recordings are shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); credit “Motifwright”. Sound sources and their licences are listed at the bottom of the album page.

## What is inside
- **40 rule cards** on harmony, melody, form, arrangement, rhythm, sound and mixing, each with a small Python recipe
- **36 instrument cards**: range, comfortable register, velocity behaviour, sound libraries (most of them free)
- **Tools**: intent checker, MIDI compiler (the same seed gives the same file), a writer that turns a hand-written score (JSON, any number of tracks) into MIDI, MIDI linter, humaniser, text view of a MIDI file, loudness and spectrum measurement, seamless loop maker, a builder for an empty REAPER template
- **Four skills**: `studio` (the core), `compose`, `critique`, `save-taste`

## Install
**What you need**
- [Python](https://www.python.org/downloads/) 3.10 or newer
- [Claude Code](https://code.claude.com/docs/en/setup), or another agent that reads `SKILL.md` files
- For sound: a music program and sound libraries. **They are not included, you download them yourself**; see [Hear it with real instruments](#hear-it-with-real-instruments).

**Steps for Claude Code**
1. Open a terminal and install the plugin:
   ```text
   claude plugin marketplace add etemkambur/motifwright
   claude plugin install motifwright@motifwright
   ```
   Inside a running Claude Code session the same commands start with `/plugin` instead of `claude plugin`.
2. Install the Python packages:
   ```text
   pip install numpy scipy pyyaml librosa matplotlib
   ```
3. Go to an empty folder for your music and start a **new** session with `claude`.
4. Check: type `/motifwright`. The four skills should appear in the list.

**Other agents:** download this repository (green **Code** button → Download ZIP) and copy the four folders in `skills/` side by side into the skills folder of your agent.

## First try
Write this in the new session:
```text
Compose a calm 30-second menu loop for piano and strings.
```
You get a `.mid` file. **A MIDI file holds notes, not sound.** If you double-click it, Windows plays it with its old built-in sounds, which is not how it is meant to sound.

## Hear it with real instruments
The plugin comes without sound libraries and without audio plugins, because they belong to their makers. The skill does not download or load them for you. Pick one way:

**Quick: listen in five minutes.** Install [MuseScore Studio](https://musescore.org/en) (free) and open the `.mid` file in it. It has simple built-in instruments.

**Better: real recorded instruments**
1. A music program. [REAPER](https://www.reaper.fm/) has a 60-day trial, then a personal licence costs 60 dollars. FL Studio, Ableton Live, Cubase and others work too.
2. [Sforzando](https://www.plogue.com/products/sforzando.html) (free), the player that runs inside your music program and opens `.sfz` sound files.
3. [Virtual Playing Orchestra 3](https://virtualplaying.com/virtual-playing-orchestra/) (free): strings, woodwinds, brass, piano. Download the *Wave Files* (about 600 MB) **and** one of the script packs, and extract them all into the same folder.
4. Drag the `.mid` file into the music program. Put Sforzando on every track and open the matching `.sfz` file, for example a cello for the cello track.

More free libraries: [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) (about 3 GB), [Sonatina Symphonic Orchestra](https://github.com/peastman/sso). The instrument cards name others for guitar, bass, drums and electric piano. Check the licence of each one.

Tell the agent where your libraries are ("my sounds are in `D:\Sounds`"). The folders in the cards are only examples. The intermediate steps differ between music programs; the author uses REAPER, the others were not tried.

## If something goes wrong
| What you see | What to do |
|---|---|
| `No module named ...` | Run the `pip install` line above with the same Python that `python` starts |
| No sound in your music program | The track has no instrument yet; load one on every track |
| The skills do not appear | Start a new session, or type `/reload-plugins` |
| It sounds like an exercise | Say what is missing ("the melody never rises"), or save your taste first |

## Use
- `Compose a calm two-minute menu loop, felt piano and strings, a little melancholic.`
- `Critique this track: renders/menu/menu.wav`
- `Save my taste: I like dry piano, no big reverb tails.`

It writes a short sketch first and asks before it makes the full track.

## Language
Skills, workflows and the rule index are in English and Turkish. The detailed rule, instrument and style cards and the eight background volumes are in Turkish; the agent reads them and answers in your language. Tool messages are Turkish, with a glossary in `SKILL.md`.

## Limits
- The compiler writes a three-track skeleton: melody, chords and bass. By itself it sounds like an exercise; the agent has to write the real theme and parts with `nota_yaz.py`. The compiler does not apply the rule cards by itself; the agent has to do that from the cards.
- No tool puts the MIDI into the REAPER project or loads instruments. You do that by hand.
- Instrumental music only. No vocals, no lyrics, no audio generation.
- An agent that cannot hear judges by measurements. Listen yourself before you decide.
- Paths such as `C:\SoundBanks\...` in the cards are examples. Free library names are given so you can put your own path there.

## What was tested in v1.0
- 83 automatic tests of the tools pass.
- Two AI agents that had never seen the skill wrote a one-minute piece each: a calm loop in D minor, 3/4 (English request) and a tense cave loop in D Phrygian, 5/4 (Turkish request).
- The first results were tidy but close to an exercise. The missing tool (`nota_yaz.py`) and clearer instructions were added, and the cave piece was written again. Its author now calls it a simple but playable game cue with a short theme. You find it in `skills/studio/kb/intents/_ORNEK_NOTA.json`.
- These checks were made on the notes, and the REAPER template was not part of them.
- Later the demo and the fifteen album pieces were made. The author listened to every piece and approved it; other people have not tested them yet.

## Update
`claude plugin marketplace update motifwright`, then `claude plugin update motifwright@motifwright`. An update replaces the plugin folder, so keep your own `TASTE.md` and intent files in your project folder.

## License
The skills and tools are under [MIT](LICENSE). The recordings (demo and albums) and the cover images are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); credit "Motifwright".

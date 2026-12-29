# Constraint cards (habit breakers)

Creativity grows with constraint. Every track carries **one** card in `intents/*.json` as `global.kisitlama_karti`. Selection: `card number = (seed % number_of_cards) + 1`. The agent does not swap the chosen card; it is redrawn if the user asks.

1. No drums/percussion in the first 16 bars.
2. The melody uses only 5 different pitch classes.
3. The tonic chord of the piece is never heard in the first 24 bars.
4. No single chord progression repeats throughout the piece (at most 2 times).
5. The climax does not come before 60% of the piece.
6. The bass plays only two different notes in the first section.
7. No section is a multiple of 8 bars (sections of 7, 9, 10, 12, 14 bars).
8. The main motif starts only in its inverted form; the upright form waits until the climax at the latest.
9. The opening instrument must not have been used in the first 3 places in the other pieces of the portfolio.
10. The piece ends in silence (the last 4 bars are only the reverb tail and a single note).
11. The stereo field is mono in the first half and widens in the second (above 140 Hz).
12. No chord's root is played in the bass (inversions / pedal).
13. The rhythmic skeleton contains a single polymetric layer.
14. The melody has silences longer than 2 bars at least 3 times.
15. One instrument takes on 3 different roles (bass, melody, texture).
16. The dynamic peak is felt not loud but in a moment of silence (contrast before and after).
17. Use only one modal colour (dorian, lydian or phrygian); no functional dominant.
18. The piece has a single high-frequency flash (< 8 bars).
19. One layer plays a single note (drone) throughout and enters a different timbre in each section.
20. The tempo is not constant; at least 2 changes of direction (accelerando/ritardando).
21. The first note of the melody is the last note of the piece (circular close).
22. The whole piece is written for 3 instruments; the line-up does not grow, the roles change.
23. The rhythm is written before the melody; the melody sits only in the gaps of the rhythm.
24. The main melody stays within one octave (12 semitones); energy changes through line-up and rhythm.

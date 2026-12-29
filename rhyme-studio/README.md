# Amenti Rhyme Studio

The fake book is the studio's standard tool (Ian, 28 Dec 2026): one page per song, where Ian places every word, sound and chord on the beat himself.

## Songs
| song | folder | page |
|---|---|---|
| Heartless Hinds (Tybalt vs Romeo), finished at v23 | `heartless-hinds/` | https://claude.ai/artifact/5rLWUhdVnTK3k95MdXhLsH |
| Song two (Juliet; "the church of San Zeno") | `song-two/` | artifact "Song two fake book" |
| It was the roar of the crowd (the yard band, I.1) | `roar-of-the-crowd/` | https://claude.ai/artifact/SJYLHvVJSv1yKnevB32USZ |
| Star-crossed lover (the party band, I.5) | `star-crossed-lover/` | https://claude.ai/artifact/AoPgfqSGptn6rbcEhsz8sr |
| I dreamt a dream (the feast band, I.4) | `i-dreamt-a-dream/` | https://claude.ai/artifact/G2dAgmQXbyYy3p3ZNiKJPg |
| Fortune's Fool (new; from the III.1 duel scores, words to come) | `fortunes-fool/` | https://claude.ai/artifact/YCAUw2RF28HW6VTahwfbpQ |

## How a song is made
1. **Write:** a page with `"sketch": true` in `song.json` plays guitar and drums from the chords on the page (any chord, any tempo). Ian changes chords, names parts, types lines on beats, adds sounds.
2. **Record:** read the page's database document `song/placement`. Voice the typed lines with the voice sampler (natural pace, cut only at pauses, never pitch-shifted or stretched) and build the band. `band.wav` and `voices.wav` replace the sketch.
3. **Place:** Ian drags, cuts, duplicates, sets louder and softer, adds sounds, leaves notes.
4. **"Check the fake book":** save the document as `placement.json`, then `fakebook/bake.py SONG_DIR WAV_DIR placement.json OUT.mp3` (seconds, no rebuild). It prints what must be recorded and his notes. Then `fakebook/check.py` to confirm every word can be made out, write the document back as `{rev, off, ...}` with the new `rev`, and publish `song.json`.

## Songs from the play
The three play songs were split into band and voices from their own builds (`build.py` / `stems.py` in each folder, run in the sandbox with the song's takes); word marks by `fakebook/words.py` (whisper word stamps matched to the lyric).

## Files
`fakebook/template.html` the page · `make.py` builds a song's page · `bake.py` applies placements and mixes · `check.py` transcribes the mp3 · `sprites.py` builds `shared/tray` (16 sounds) and `shared/kit` (15 chords, drums); a song in another key needs its own bells and flourishes: `sprites.py OUT semitones`.

## Rules learned on song one
- Words are spoken over simple minor chords, guitar and plain 4/4 drums. No jazz, breakbeats or bass guitar.
- A sound at the voice's level on top of a word hides it: check the word, then lower the sound.
- Everything in `song.json` must be inside `voices.wav` (one line was silent on the page from v18 to v22).

## Song two: how to say it
- "Benvolino" is Ian's choice, to rhyme with San Zeno (29 Dec 2026). Say ben-vo-LEE-no and san ZEE-no, so the two rhyme fully.

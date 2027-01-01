# Amenti Rhyme Studio

The fake book is the studio's standard tool (Ian, 28 Dec 2026): one page per song, where Ian places every word, sound and chord on the beat himself.

## The songbook (the permanent home)
**https://ianingram.github.io/Amenti-Readings/rhyme-studio/** (Ian, 29 Dec 2026: "save the fake book to the repo so it has a permanent home; songs will stay on their individual sheets, so we can have a book of songs; when ready we can export the finished mp3s or their sheets").
- `songs.json` lists the songs in order: folder, where it belongs, state, Claude page (`edit`), finished `mp3`. Contents page and sheets are written by `fakebook/book.py`; never edit them by hand.
- `"hide": true` in `songs.json` keeps an unfinished song off the contents page (Ian, 30 Dec 2026); its sheet still opens by its link. Remove it when the song is done.
- **Editing happens only on the song's Claude page.** The book's sheets play, print and download; they do not save changes, so there is one set of edits.
- **Every time a song changes** ("check the fake book", new song, new words): save its database document as `<song>/placement.json`, put its page's `band.mp3` and `voices.mp3` in an audio folder, run `book.py`, send the stage folder to the Media Door (`to-door.yml`, folder `rhyme-studio`), unstage, commit, check the page live. Only new recordings need files; songs without any keep the ones already on the door (AUDIO_DIR may be empty). `sheet` in `songs.json` names the kept take's folder (In the Garden: take 1, the one in the play).
- **Finished song:** its mp3 goes to the door as `rhyme-studio/<song>/<song>-vN.mp3` and into `songs.json`; lossless band, voices and tray go to `rhyme-studio/masters/`.
- **Sheet export:** "Print or save as PDF" on the sheet (letter, two bars a line).

## Songs
| song | folder | page |
|---|---|---|
| Heartless Hinds (Tybalt vs Romeo), finished at v23 | `heartless-hinds/` | https://claude.ai/artifact/5rLWUhdVnTK3k95MdXhLsH |
| **Meet Me at Zeno** (song two, named by Ian 31 Dec 2026; Juliet and Romeo), finished at v1, 1 Jan 2027 (Ian: "call it finished, any changes can be added later") | `song-two/` | artifact "Meet Me at Zeno fake book" |
| It was the roar of the crowd (the yard band, I.1) | `roar-of-the-crowd/` | https://claude.ai/artifact/SJYLHvVJSv1yKnevB32USZ |
| Star-crossed lover (the party band, I.5) | `star-crossed-lover/` | https://claude.ai/artifact/AoPgfqSGptn6rbcEhsz8sr |
| I dreamt a dream (the feast band, I.4) | `i-dreamt-a-dream/` | https://claude.ai/artifact/G2dAgmQXbyYy3p3ZNiKJPg |
| Fortune's Fool (new; from the III.1 duel scores, words to come) | `fortunes-fool/` | https://claude.ai/artifact/YCAUw2RF28HW6VTahwfbpQ |
| In the Garden (C. Austin Miles, 1912, public domain; Juliet sings it on her balcony, II.2; harp from the hymn's own four-part score) | `in-the-garden/` | https://claude.ai/artifact/7YDWAPvTeTrQxwAjiVAG1b |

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

## Meet Me at Zeno (song two): how to say it
- San Zeno is said "san ZEE-no". The cousin is Mercutio (Ian, 30 Dec 2026; it was "Benvolino" first): the promise is to stand with him in the feud, which ties the song to Heartless Hinds.
- Romeo speaks in his Heartless Hinds direction (light young tenor, ~160 Hz); "low" or "close" in the direction drops him to ~125 and he sounds too old.
- Mercutio rhymes with Romeo (Ian, 31 Dec 2026): four syllables, mer-KYOO-shee-oh. In the sampler write "Mercue-shee-oh".

**The garden opening (31 Dec 2026), for the garden scene, not song two.** Ian asked for "about 10 seconds of intro for the song and romeo moving about the garden" and "images of this as well" in the wrong chat; it was built on song two and taken out again. Kept for the chat that works on the garden: the opening mixed (crickets, over the wall, steps, nightingale, "He jests at scars" at 5.8 s, night fading out by 20 s) at `https://amenti-media.ingram-ian.workers.dev/m/rhyme-studio/spare/garden-opening-v1.mp3`; Romeo's line alone, dry, `.../spare/garden-he-jests-v1.mp3` (sampler song-two-10 take 1); `spare/garden-opening/garden.py` makes the sounds (BigSoundBank CC0: 1470, 0426, 2452, 3216, 3088); `spare/garden-opening/pics.py` lists the pictures in order, all from Romeo and Juliet episodes 6 and 7 (the first seven are the garden).
The page engine can now also do this for any song.json: a bar of `NC` is silent, `drumsFrom` = the drums' first bar, `ease: [bar, bar]` = the guitar comes up from soft, `pics: [[beat, file]]` + `picbase` = a "Watch with pictures" button.

**Song two's opening (31 Dec 2026).** Ian: "start with some rain sound and thunder … also with a guitar solo 12 string". `song-two/storm.py OUT_DIR STEEL_SAMPLES_DIR`: two bars of rain and thunder, then the 12-string alone for four bars and over the band for four; Juliet enters at bar 11 (`SH` in build.py). The 12-string is built from FreePats' FSS steel-string guitar (Gary Campion, FlameStudios; GPL 3 with the exception for music made with it; https://freepats.zenvoid.org/Guitar/steel-acoustic-guitar.html). `bandFrom` in song.json = the band's first bar (earlier chords are written, not strummed).

**Song two's Latin choir (31 Dec 2026).** Ian: "a choir chorus … to give the song lift", "a latin choir", "not so close to the mic", "towards the end". `song-two/choir.py VENI.mp3 OUT_DIR`: a real recording of the sequence *Veni sancte spiritus* (Membeth, Wikimedia Commons `File:Veni.sancte.spiritus.ogg`, public domain; copy on the door at `rhyme-studio/song-two/source-veni-sancte-spiritus.mp3`), verses 1 and 5, played 5% slower so its E flat is the song's D, cut only at the breaths, in a church, with VSCO 2 CE strings (CC0) under it. Verse 1 from bar 56, verse 5 from bar 73, after Romeo's truce with Tybalt (bars 59-72); the chords there follow the chant. Sketch songs now play through a peak limiter (`master()` in the template).

**The band can breathe (31 Dec 2026).** In song.json: `rests: {guitar: [[from, to]], drums: [[from, to]]}` (bar indexes from 0, `to` not included) and `hits: [bar]` = one chord on beat 1, left to ring. Meet Me at Zeno uses them for its ending: drums out at "Here's much to do with hate", strings alone under "My Juliet waits", everything back with the choir, then Juliet alone and one far bell.

**Meet Me at Zeno production board (1 Jan 2027).** Ian: "create a production board for this song". `tools/board/build_song.py rhyme-studio/song-two/song.json OUT --thumbs DIR --tray TRAY.json` makes the Romeo and Juliet board's page for the song: each sung line is a cue at its time, each picture sits on the last line before it (its own time kept as `durs`), the tray holds new takes (session 220, San Zeno) and, behind "show every scene's spares", every Door picture in neither the play nor the song. Artifact "Meet Me at Zeno Production Board" (275fe62d-d7d6-40dd-8621-b98e6e6f55d3), db `layout/e1` and `notes/f-<file>`. "check the board" = read layout/e1 and write it back into song.json `pics` (a spot left as it was keeps its beats; a changed spot spreads its pictures evenly over its time).

**The Videos (1 Jan 2027).** Ian: "we need a place for all the videos. The rhyme studio is where we make them"; "A for now, B later, once we have all the edits and polishing in". `rhyme-studio/videos/` plays each song's video LIVE from the play: the scene's recording from one cue's mark to another's, with the pictures and clips as art.json places them today (spots by marks, `at` spots by word position, `durs`, the rest spread; `move: push` honoured), so board changes show at once. In it: In the Garden (ep07 cues 2–3), Star-Crossed Lover (ep05 12–13), the Finale (ep24 117 to the end), and Meet Me at Zeno (opens its sheet). Later (Ian: "B later"): render each to an mp4 on the Door and add a Download button. Linked from the contents page (`book.py` header).

**Heartless Hinds pictures (1 Jan 2027).** Ian: "what about Heartless Hinds, that is also a video". A first cut of 52 pictures on the beat in `heartless-hinds/song.json` (`pics`, `picbase` = the R&J art on the Door): Tybalt's carriage (intro), his fencing cards and sneers (his verse), the crowd (hooks), the fiddler (break), Romeo (his verse), the Delacroix duel clips in the rain ("one blade … that's a kill" on his fall), the houses (end). Its board: artifact "Heartless Hinds Production Board" (f449788a-efa8-48e4-b38e-73f358227c70), built by `build_song.py` with the III.1 and II.4 play pictures in the tray (`/home/claude/hinds-tray.json` style: [{tag: file, note}]); "check the Hinds board" = `apply_song.py` as for Zeno (and the song's Claude page needs the pictures as files if it should show them). On the Videos page it plays its finished mix (`heartless-hinds-v23.mp3`) with these pictures.
- Heartless Hinds video (1 Jan 2027, Ian: "loop the intro to give the pictures breathing room"): `heartless-hinds-v24.mp3` = v23 with the intro's drum bars (beats 8–16) played twice more (+9.2 s, cuts on the beat, 12 ms crossfades). The Videos page maps the song's beats onto it (`loop: {at: 16, add: 16}`: the intro's pictures spread over twice the time, everything after shifted 16 beats). The song's own sheet and its download are still v23.
- 1 Jan 2027: Ian renamed the song "Prince of Cats" (was "Heartless Hinds"). Titles changed on the contents page, the Videos page, the sheet and song.json; the folder and mp3 names stay heartless-hinds so every link still works.
- 1 Jan 2027 "check the fake book" (Prince of Cats): thunder copied to beat 219.5 (+3 dB), the draw at 221.5, the thunder at 224.5 (+3), "A plague on me and a plague on you!" repeated at beat 282, the blade riposte +6, the two HEYs at 256/260 +3, "name" at 240. Baked from the v23 masters to v25; the video mix is v25-video (the longer intro).
- 1 Jan 2027 (Ian: "add the boys choir to the zeno mix"): the Berlin Staats- und Domchor, Mass in the Eighth Mode (1926, public domain; the part Ian chose from the sampler), far off in a stone church, as clip `c-boys` (Choir) at beat 314 — the quiet ending, where the band rests. Appended to the end of voices (voices-86477b8d.mp3) so no other clip moved; tape-speed 0.49 semitone slower to concert pitch, as choir.py does.
- 1 Jan 2027: Meet Me at Zeno's lossless masters are on the door in `rhyme-studio/masters/` (`meet-me-at-zeno-*-v1.flac`, 44.1 kHz): `band`, `voices` (spoken lines and choirs, with the room), `effects` (rain, thunder, guitar solos, strings, bell) and `mix`, all from beat 0 with Ian's placement of that day; `takes`, `kit` and `tray` are the raw sounds the sheet plays from. Only the boys' choir comes from an mp3. Made with `fakebook/stems.py`.
- 1 Jan 2027 (Ian: "we should fade the ending no stopping dead"): `fadeEnd: [beat, beat]` in song.json takes the sound down to nothing between the two beats and ends the song there, even past the last bar; `fadeOut` + `fadeSecs` do the same for the picture. Meet Me at Zeno: sound 350–374, picture from 356 over 9 s, so the boys' choir fades instead of being cut. `meet-me-at-zeno-mix-v2.flac` has the fade; the stems stay unfaded.

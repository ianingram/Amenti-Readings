# Romeo and Juliet — sound sources

Built by `build-sound.py`. Instruments: **VSCO 2 Community Edition** (CC0; credit: *orchestral
samples by Versilian Studios; organ sampled by Simon Dalzell of Ivy Audio*) — solo violin
(arco and pizzicato), viola section pizzicato, flute without vibrato, tenor drum, organ.

| file | made from | licence |
|---|---|---|
| `feast.mp3` | a galliard in D dorian, written for this production: "lute" (solo violin pizzicato), "recorder" (flute, no vibrato), viola bass, tabor | CC0 |
| `score-lovers.mp3` | the lovers' theme, written for this production: solo violin over a harp of viola pizzicato | CC0 |
| `score-organ.mp3` | a slow chorale on the VSCO organ, for the wedding and the dirges | CC0 |
| `verona.mp3`, `chamber.mp3` | *La fontaine de la place* (aldor) + *Turdus merula 2* (Oona Räisänen) + a church bell far off | PD |
| `garden-night.mp3`, `dawn.mp3` | *Common Nightingale's song 2* (Digweed1, CC0) + *Common blackbird singing* (tinga, CC0) + built crickets | CC0 / PD |
| `cell.mp3`, `tomb.mp3` | built stone quiet, drips and wind (*Howling wind*, CC0), blackbird outside | CC0 + synthesized |
| `passing-bell.mp3` | built: one deep stroke of a bell, for every death | synthesized |
| `knock.mp3` | *Knocking on wood or door* (stephan) | PD |

Borrowed by URL: the sword clash (Treasure Island), the dread (Dracula).
| `prologue-chorus.mp3` | the Prologue in time (built by `build-prologue.py`): Shakespeare's fourteen lines, each the engine's own render in his voice (Charon + his ledger style), fitted to one bar of 4/4 at 76, over tabor, viola-pizzicato bass and lute, a kettle drum on every fourth beat and a clash of swords on every sixteenth (VSCO 2 CE, CC0; the clash built below) | voice service + CC0 |

## The swords — played as instruments (5 Oct 2026)

Built by `build-swords.py`, entirely synthesized; no recordings. Each blade is a tuned
steel bar (a free bar's modes, 1 : 2.76 : 5.40 : 8.93 : 13.34, each a beating pair),
ringing in the play's key — D, F, A and C.

| file | what it is |
|---|---|
| `sword-clash.mp3` | the broad clash: blade full on blade, D and A roaring, a four-second ring |
| `sword-parry.mp3`, `sword-beat.mp3`, `sword-wring.mp3` | tip on tip; a knock aside; steel sliding along steel |
| `sword-swish.mp3` | a blade cutting the air close past the microphone, the edge whistling on A, bent up as it comes and down as it goes |
| `fight-brawl.mp3`, `fight-brawl-2.mp3` | I.1: the servants' fray; Benvolio and Tybalt |
| `fight-mercutio.mp3` | III.1: Mercutio and Tybalt — quick parries, a long bind, the thrust |
| `fight-romeo-tybalt.mp3` | III.1: Romeo's fury, broad blow on broad blow |
| `fight-paris.mp3` | V.3: Paris and Romeo, the vault ringing |

## The recorded scenes — `scene-ep01-v1.mp3` … `scene-ep11-v1.mp3` (11 Oct 2026)

Each file is a whole scene (Prologue and Act I, Act II), mixed in the studio sessions with Ian:
voices, rooms, sound and score in one file. The cue sheets carry `"audio"`, `"through"` and
`"marks"` on their first cue; the player plays the file and follows the lines.

**Voices.** The cast's Gemini voices (Vertex `gemini-2.5-pro-tts` through the Amenti Worker),
rendered as test renders; 1.1 in the original style, the rest in the conversational style.

**Recordings.**
- BigSoundBank (CC0, site-wide licence): 0039 0095 0103 0110 0112 0128 0129 0137 0148 0222 0362
  0480 0496 0498 0516 0606 0610 0611 0666 0682 0740 0771 0785 0868 0916 0999 1022 1023 1060
  1103 1189 1192 1193 1204 1205 1299 1300 1318 1319 1331 1420 1470 1543 1643 1650 1660 1704
  1764 1806 1807 1808 1841 1842 2195 2452 2453 2454 2580 2728 2857 2953 2954 2955 2969 3087
  3113 3115 3515 3537 3542 3588 3590 — `https://bigsoundbank.com/UPLOAD/mp3/NNNN.mp3`
- Freesound, courter, "Sword Clashes (Assorted)" — CC0 (downloaded by Ian).
- Freesound horse recordings and the Bruges cart used in Dracula (see `dracula/sound/SOURCES.md`).
- VSCO 2 Community Edition (CC0): low strings, marching snare, bass drum, horns, trumpets,
  trombone, and the balcony's horns and strings.

**Synthesis (our own).** The steel ring and blade-on-blade scrapes, the swishes, the sword
draws, the cannon and the shells' hiss, the heartbeat; the dance in D.

## 9 Dec 2026: moved to the Media Door
This production's pictures and sound now live on the Media Door (Cloudflare R2) at https://amenti-media.ingram-ian.workers.dev/m/romeo-and-juliet/site/<the same path as before inside romeo-and-juliet/>. The GitHub copies were removed (they remain in history). Licences above still apply.

## Sword draws — real recordings (Ian, 9 Dec 2026: "metal scraping against metal as the sword is drawn")
Freesound, CC0 (public domain dedication), from the high-quality previews; the piazza's stone room added (2.2 s, a little more than dry, Ian's ask).
| file | recording |
|---|---|
| `rj-sword-draw-a-v1.mp3` | *Sword from sheath.wav* by Aleks41 — https://freesound.org/s/449552/ |
| `rj-sword-draw-b-v1.mp3` | *Sword Drawing 1.wav* by paulfabb — https://freesound.org/s/577619/ |
Used alternately (keys `sword_draw_a`, `sword_draw_b`), so no two draws sound alike. On the Media Door at `romeo-and-juliet/site/sound/`.

## The fights, v2 — the steel made real (Ian, 9 Dec 2026)
`fight-mercutio-v2.mp3`, `fight-romeo-tybalt-v2.mp3`, `fight-paris-v2.mp3`: October's choreography (4/4 at 112), rebuilt by
`build_fights.py` (sandbox) around the real sword draws above. Blade-on-blade binds and slides are slices of the two draws;
the strikes are this production's clash, parry and beat; the air is BigSoundBank #0128 (CC0) and the swish, slowed and darkened
for slow wide whips, quickened and brightened, close and nearly dry, for fast whips past the ear. Piazza reverb for III.1, the
vault for V.3. The v1 fights stay on the door, unused.

## The fights, v3 — the ring taken out (Ian, 16 Dec 2026: the clashes sounded like bells)
Same choreography and sounds as v2. Each strike keeps its impact (~60 ms), then is choked (35 ms decay) and notched at its
ringing partials (clash 446/586 Hz, parry 1.39/3.85 kHz, beat 521/1436 Hz); the room comes from the piazza or vault reverb.
Builder `build_fights_v3.py`. Mercutio's passing bell is a separate sound and stays.

## I.1 rebuilt, 19 Dec 2026 — `scene-ep01-v6.mp3` (sandbox scripts kept here: `ep01-market-bed.py`, `ep01-fix-swords.py`, `ep01-mix.py`)
Ian: too much whistling, one laugh repeating close to the mic; birds too loud and close; the sword draw at "Draw thy tool" was bad; the bell-like ("tinkerbell") sword rings; wanted the melon cut and the sword through the air heard.
- **Market under the servants' opening**: talk without words, grains of BigSoundBank (CC0) outdoor markets 2728 2729 3378–3381, outside talks 2968–2970, walla 0684, crowds 3515 3516 (low-passed, pieces with whistles or bursts dropped); birds far off — sparrows 1068, morning birds 0222, blackbird 3503 — about 11 dB under the crowd, softened above 4 kHz; two distant group laughs built from 0490 and 0475. Two eating pauses (9 s, 3 s) cut in for the melon montage.
- **Swords**: the ring taken out of the October clashes (long tonal partials removed in the fight passages only); the sword draws are Freesound CC0 *Sword Drawing 1.wav* by paulfabb (`rj-sword-draw-b-v1.mp3`); the sword through the air BigSoundBank 0128 and whooshes 1795–1798; the melon chop a zucchini on a board (2069) pitched down with a carrot crunch (1598).

| BigSoundBank 0831 "Fireworks" (Polinyà de Xúquer) | I.1 (v12): the Prince's rockets and shells over the brawl, 40–55.5 s, low-passed 5 kHz | CC0 |

## I.1 brawl rebuilt, 20 Dec 2026 — `scene-ep01-v17.mp3` (`sound/ep01-fight.py`)
Ian: a broken drum under the fight, no score, tinkerbell clashes, a fanfare that sounded like strings. Lines 34–65 re-voiced (voice-sampler, `tools/sampler/rj-i1-fight.json`).
- Score: VSCO 2 Community Edition (CC0) — cello and viola spiccato, cello/viola sustains, timpani hits and rolls, snare hits, taps and rolls, bass drum, F horns, trumpets (the Prince's fanfare).
- Real sword clashes: Freesound, courter, "Sword Clashes (Assorted)", CC0 (the fencing game's `rj-game-clash-*`). The synthesized `sword-clash/parry/beat/swish` are no longer used in I.1.
- Draws and scrapes: `rj-sword-draw-a/b-v1` (Freesound CC0, credited above). Air: BigSoundBank 0128.
- BigSoundBank (CC0): 1025 wooden blows (bucklers, clubs), 1643/1645/1647 plates, 0516 chairs, 2452/2454/2456 falls, 2980/2982/3382 protest crowds (shuffled grains, no words), 0831 fireworks.

## The yard band, 20 Dec 2026 — I.1 `scene-ep01-v19.mp3`, I.2 `scene-ep02-v2.mp3` (`sound/band.py`, `ep01-band.py`, `ep02-band.py`)
Ian: a low-fi score after the riot, 4/4 backbeat, light strings — a band in the yard below as Romeo and Benvolio walk; at the scene's end the band stops, talks, counts in and plays on into I.2.
- The tune is ours, written for Ian's refrain ("It was the roar of the crowd…") and the approved verses; D minor, 92 bpm.
- Instruments: VSCO 2 Community Edition (CC0) — solo violin, viola section, harp (played short, as a lute), contrabass pizzicato, tumba, conga, quinto, tambourine.
- The musicians' talk and count-in: voice-sampler (`tools/sampler/rj-i1-band.json`) — First Musician (Orus), Second (Puck), Third (Achird). The lead singer speaking the refrain after the count-in (v20): Enceladus, `tools/sampler/rj-i1-singer.json` take 5, cut into half-lines placed on the tune's beats. Their laugh: BigSoundBank 0490 and 0475 (CC0), as a small group, far off. Birds under the tail: as in I.1.

## The landing page's Prologue and the duel on the bridge, 20 Dec 2026 — `prologue-chorus-v2.mp3` (`sound/prologue-v2-steel.py`), Amenti-Studios `romeo-and-juliet/duel.js`
Ian: "something is off" in the opening preview; the fencers "just puppets going back and forth". The October clash (a tuned bell) and its whistle were taken out of the Prologue (least squares, then its partials notched while it would ring) and real clashes put in at the same instants: the sword academy's recorded clashes (Freesound, courter, CC0), cut short, with a blade through the air (BigSoundBank 0128, CC0). The duel now fences — beats, lunging thrusts, high and low parries, ripostes, cuts on hanging blocks, binds — and its contacts are heard with the sword academy's clash, parry, beat, bind and thrust recordings, each cut short in the browser so nothing rings.
- The drum corps under the duel (Ian, 20 Dec): VSCO 1 Percussion (CC0) marching snare (snare3 ppp–f, click) and side snare (snare1 ppp–mp), cut at the stroke, one gain for all (`rj-corps-*-v1.mp3`). Under the Prologue the duel keeps the sonnet's 8ths and the snares answer the minor strikes in 8ths and 16ths, fading through the couplet.

## I.4 · the feast band's dream song (22 Dec 2026)
`scene-ep04-v3.mp3` — Ian's lyric (after Mercutio's dream lines), our tune (`sound/dream.py`: G major, 4/4, 108 bpm; fiddle, recorder, lute, bass viol, tabor — VSCO 2 Community Edition, CC0), cut into the scene three times by `sound/ep04-dreamsong.py`. Lead singer: Gemini voice Puck (sheet `tools/sampler/rj-i4-dreamsong.json`); call-backs Sadachbia and Iapetus. Hall murmur: library bed `tavern` (CC0), low-passed.
`scene-ep04-v4.mp3` (22 Dec): Benvolio's lines re-spliced from v1 with a smooth room tone (no patched snippets) and the street's own reflections (`benvolio-splice-v2.py`); Romeo's speeches 1.1× quicker with his pauses kept (`ep04-romeo-quicker.py`); the street at night (`ep04-street.py`): library beds and one-shots `rome_night`, `horse_walk_up`, `horses_halt`, `horses_start`, `cart`, `horse_snort`, `horse_neigh`, passers-by from `tavern` (low-passed, no words); then the dream song as before.
`scene-ep05-v4.mp3` (22 Dec): six seconds of the hall before the first line, then under the servants' talk — running steps (BigSoundBank 1318, 0514, 1028), plates (1643–1650), cups and spoons (1192–1196), glasses (0471, 0472), the din of voices from restaurant talk (3542, 3376, 0624, 0480, 2561; shuffled, low-passed, no words); thinning as Capulet welcomes the guests (`ep05-bustle.py`). All CC0.
`scene-ep05-v6.mp3` (22 Dec): Capulet's lines to Tybalt re-voiced (Charon, `tools/sampler/rj-i5-capulet*.json`) so his temper rises; coughs BigSoundBank 2187, 2184 (CC0).
`scene-ep06-v4.mp3`, `scene-ep07-v3.mp3` (22 Dec): the orchard at night without the looped bed — BigSoundBank (CC0) night insects 0425, 0426; crickets 1470, 3090, 3187; nightingale 3086, 3088; tawny owl 0429, 0936; built by `act2-night.py` over the 18 Dec mix (`act2-mix.py`, `act2-run.py`).

## II.1 v5 (22 Dec 2026) — the friends drunk at the wall
`scene-ep06-v5.mp3`, built from v4 by `ep06-laughs.py`: the two friends laughing together after "home to bed", "the ape is dead", "appear to us" and "a poperin pear", Mercutio falling down after "too cold for me to sleep" (a body into the grass, the bottle knocking, both laughing), bottles clinking as they come up the lane. BigSoundBank (CC0): men laughing 2561, 0490, 0489; body fall 2453; two wine bottles clinking 0230. Gaps filled with the scene's own night.

## I.5 v7 (22 Dec 2026) — the party song
`scene-ep05-v7.mp3`: the band's song opens the scene and plays on under it (`ep05-party-song.py`, `ep05-party-build.py`). Our tune (A minor, 120 bpm); words: the Prologue (Shakespeare) through its third quatrain, and Ian's hook "Star-crossed lover, he's my star-crossed lover / Star-crossed lover, she's my star-crossed lover". Instruments: VSCO 2 Community Edition (CC0) — harp as lute, violin section, solo violin, cello, bass drum, snare, cymbals, tambourine, congas — and our own synthesis at the lift-off (kick, hats, saw bass, stabs, riser). Voices: Gemini Pro TTS through the voice sampler (Puck lead; Sadachbia and Iapetus on the hook and the do-do-do). BigSoundBank (CC0): crowd 3515, restaurant talk 3542/3376/0624 (grains, no words), applause 0237/2363, cheering 2479, chat outside 2970; library: horses walk up/halt/start, snort, neigh, cart, steps, palace night. Juliet's cue 35 re-voiced (Kore, sampler take 2; `ep05-juliet35.py`).

## I.4 v6 (22 Dec 2026 evening) — "Spanish ladies next" and the guitar solo
`scene-ep04-v6.mp3`: the scene to the third cut-in unchanged (v5); cut-in C rebuilt (`ep04-dreamsong-c.py`): line 10 re-voiced "he dreams of Spanish ladies next" (Puck, voice sampler, `rj-i4-dream-next.json`), then a four-bar guitar solo, the guitar staying on under the rest of the story. Guitar: our own plucked-string synthesis (Karplus-Strong). Band: VSCO 2 CE (CC0).

## I.5 v8 (22 Dec 2026 evening)
`scene-ep05-v8.mp3`: v7 played the song's voices 1.84x too fast (24 kHz takes read as 44.1 kHz — "chipmunks", Ian); the takes are now decoded at the mix rate. Nothing else changed; marks as v7.

## I.5 v9 (22 Dec 2026 evening)
`scene-ep05-v9.mp3`: the do-do-do becomes a techno build (Ian: "in techno … the do, do, do represents the drums"): a kick on every "do", a snare roll doubling each bar and climbing in pitch, hats opening, a riser, a beat of silence, then the lift-off 5 dB bigger. Marks as v7.

## I.5 v10 (22 Dec 2026 evening)
`scene-ep05-v10.mp3`: over the build the crowd chants "Oh! Oh! Oh! OH!" in place of the band's do-do-do (Ian) — twelve voices (voice sampler, `rj-i5-crowd-oh.json`) sliced and stacked across the hall, louder bar by bar, one huge "OH!" on the drop. Marks as v7.

## I.4 v7 (22 Dec 2026 evening) — the torches in three courses
`scene-ep04-v7.mp3` (`ep04-torches.py`): breaths of 2.2 s after "I am done", "we burn daylight, ho" and "five wits"; a torch catches and burns, the dancers and the band through the walls, a mouse on "mouse", a horse in the mud on "mire", the torches flare, gutter, a candle blown out after "in vain", a church bell far off. BigSoundBank (CC0): 1341, 3322, 0458, 0495, 0460, 1603, 3446, 0376.

## I.4 v8 (22 Dec 2026 evening)
`scene-ep04-v8.mp3`: as v7, with Romeo's "A torch for me" (cue 16) at 1.2x (Ian: "speed up the lines more for Romeo").

## I.4 v9 (22 Dec 2026 evening)
`scene-ep04-v9.mp3`: as v8, with every Romeo line in the street at 1.2x, pauses included (Ian: "he sounds sappy and sad … speed up his speech patterns in this scene … brighten the mood"). The band's cut-ins untouched.

## I.4 v10 (23 Dec 2026)
`scene-ep04-v10.mp3`: Romeo's 13 lines re-voiced (Fenrir; plain young conversation like I.1/I.2 — `rj-i4-romeo.json`), spliced into v6 with `splice-v3.py` (street room), then the torches passage rebuilt on it (`ep04-torches.py`, RATE=1.0: no speed-up now). Ian: "his voice is totally different in the torch scene".

`scene-ep05-v11.mp3` (23 Dec): the scene opens on the arrivals only (40 s, the band behind the shut doors); the Star-crossed Lover song moved whole to "Music plays, and they dance" (`ep05-party-build-v11.py`); Capulet's lines to Tybalt re-placed with his own tone from his talk with the cousin, +2 dB, and the band 3 dB lower under the quarrel (`splice-v3.py`, MATCHREF). Same sources as v10.
`scene-ep04-v13.mp3` (23 Dec): Romeo's re-voiced lines matched in tone to the lines they replaced, over the scene's own room (`splice-v3.py`); Benvolio's "Strike, drum." restored from the 21 Dec street mix before the band's last cut-in.
`scene-ep06-v6.mp3` (23 Dec): the laughs taken out at Ian's word; the fall and the bottles kept (`ep06-nolaughs.py`).
`scene-ep05-v12.mp3` (23 Dec): the hook re-sung on the tune in three-part harmony — lead, Iapetus above, Sadachbia below — with WORLD (pyworld, MIT) from the same Gemini takes (`ep05-hook-harmony.py`).
`scene-ep05-v13.mp3` (23 Dec): Ian's new hook ("She's my star-crossed lover, he's my star-crossed love / Star-crossed love, star-crossed love"), new Gemini takes (sheet rj-i5-hook-v2.json) re-sung on the tune with WORLD; a flute (intro tune, hook doubling, verse answers) and a piccolo trill in the build — VSCO 2 CE Woodwinds (CC0).
`scene-ep05-v14.mp3` (23 Dec): Capulet's quarrel re-voiced phrase by phrase (sheets rj-i5-capulet-c.json, rj-i5-capulet-goto.json) with beats after "mutiny" and "among my guests", a sneered "saucy boy", forceful "Go to!"; under it the band muffled, the din up, plates (BSB 1643/1645/1647/1649), a bottle (0230) and glasses (0471), CC0.
`scene-ep05-v15.mp3` (23 Dec): Capulet's cues 22–30 timed to Ian's own reading of the part (`ep05-capulet-ian.py`, sheets rj-i5-capulet-c/-d/-goto); the coughs added on 22 Dec taken out (filled from the hall's own quiet, and kept out of the room tone).
`scene-ep05-v16.mp3` (23 Dec): "HE SHALL BE ENDURED" roared (sheet rj-i5-capulet-roar.json) with a beat after it; the band's drums on their own under the quarrel, the party in full swing.
`scene-ep05-v17.mp3` (23 Dec): the arrivals with greetings, laughter in small groups and ladies' heels far off (BSB 2968, 0480, 2627/2629/2630), the carriage horses whinnying and snorting at the steps (0460, 0285, 1541, 0286); the kitchen and serving room under the servants (1188, 1193, 1203, 1189, 0145, 1200, 1199, 1205); footsteps into the hall (0376) in a new 4 s pause before the welcome. All CC0, all placed well back from the microphone.
`scene-ep05-v18.mp3` (23 Dec): Tybalt's and Benvolio's re-voiced lines re-spliced on the scene's own room, tone-matched (no hiss); Capulet strikes Tybalt at "Be quiet, or—" and he falls (BSB 0597 slaps, 2454 body fall, 0247 tin); the party winds down — goodbyes (2968), heels (2628), carriages leaving, servants clearing (1200/1192/1188), and a slow last tune, the hook on a flute over a viol (VSCO 2 CE). CC0.
`scene-ep05-v19.mp3` (23 Dec, final sound check): Capulet's cue 17 re-voiced — the old take spoke the cousin's words ("his son is elder, sir; his son is thirty") instead of "His son was but a ward two years ago" (sheet rj-i5-capulet-17.json); a stray fragment of Romeo's "They pray, grant thou" that had been borrowed as room tone after Benvolio's line taken out; Tybalt's lines brought up 1–5 dB to sit with Capulet's.
`scene-ep05-v20.mp3` (23 Dec): the hook sung by the lead singer alone (the two harmony voices out, Ian: several pitch-shifted voices are trouble); the drum corps through the song — a light snare cadence in the verses, the full line (sixteenths in 3-3-2, split bass drums, tenors, crashes) in the hooks, the dance and the lift-off (VSCO 2 CE percussion, CC0).
`scene-ep05-v21.mp3` (24 Dec): the hook in the lead singer's own takes, as sung — no re-pitching (Ian: the pitch shifting sounded like a computer); a big tom (low timpani with a bass-drum beater) booming through the drum corps.
`scene-ep05-v22.mp3` (24 Dec): Capulet's "Go to! Go to!" re-taken in his own register (the old take came back as a ~450 Hz shriek that read as a woman's voice); the borrowed room fill between his re-voiced words in cues 27–31 quieted (ep05-quarrel-gate.py); the hook quantized to the beat — each take warped in time only with Rubber Band (GPL, Breakfast Quay) so every word lands on an eighth note, plus a dub echo throw on each last "love" (ep05-hook-warp.py).
`scene-ep05-v23.mp3` (24 Dec): the arrivals' horse recordings (walk-up, halt, start, snort, neigh, cart — the same originals) and the steps moved across the forecourt: their close-miked tack rustle read as dresses rustling at the mic; the ladies' heels (BSB 2627/2629/2630) cut to their strikes only and set further back.
`scene-ep05-v24.mp3` (24 Dec): the applause as the dancers take the floor (BSB 0237) and the cheers at the lift-off (2479, 2363) set back across the hall (Ian: the clapping was too close to the mic).
`scene-ep05-v25.mp3` (24 Dec): under the uncle and nephew's quarrel only the cello and a plain kick-and-snare come through the wall — the flute, solo line and harp-lute rang like bells there, the tambourine and cymbal jingled, and the pitched-down conga fills sounded like burps (Ian); the looped glass clinking removed.
`scene-ep05-v26.mp3` (24 Dec): interim — everything between the quarrel's re-voiced lines (cues 21–31) silenced; the borrowed room fill there held chopped scraps of speech ("art, art, art", "and…") that Ian heard as hiccups.
`scene-ep05-v27.mp3` (24 Dec): the quarrel (cues 21–31) recorded fresh — every speech of Tybalt (Orus) and Capulet (Charon) whole, at a natural pace (`rj-i5-quarrel.json`), assembled clean with natural gaps and nothing kept from the old recording between them (`ep05-quarrel-assemble.py`); 35 s tighter. The song's end: the "star-crossed love" chant twice instead of six times, then an eight-bar guitar solo (the I.4 guitar: our own Karplus-Strong synthesis) whose last arpeggios fade under the two old men's talk.

`scene-ep06-v7.mp3` (25 Dec, Ian: "act ii scene one should end with growing violins … the youths getting into a coach at the end of the lane, and head off"): built from v6 by `ep06-coda.py` — a string choir (VSCO 2 Community Edition violin and cello sections) rising from "Come, shall we go?" through D–Bm–G–A–D to a swell and fading with the night; after the Exeunt, steps down the lane, a snort, the coach rocking as they climb in, horses starting and wheels rolling away, all far from the mic (the library horses, cart and steps used in I.5). The scene runs 24 s longer.

`scene-ep06-v8.mp3` (25 Dec, Ian: "add sound effects of approaching coach … and trailing voices and coach"): v7 plus the coach heard walking up to the end of the lane and halting under the last lines, and the two friends' own voices (their earlier lines, far back so the words are lost) trailing off down the lane and then muffled inside the coach as it rolls away (`ep06-coda.py`).

`scene-ep06-v9.mp3` (25 Dec, Ian: "add ladies voices, in the middle distance... not too close to the mic"): v8 plus the two ladies waiting in the coach — four lines ("Come, come, good sirs, make haste…", "Signor Mercutio, mind the bottle — and mind my gown!", "He will tumble in head first…", "Home, coachman, home…"), voiced by the voice-sampler workflow (run 51767324807, `tools/sampler/rj-ii1-ladies.json`, Aoede and Leda), placed in the middle distance; the coach now waits for them and pulls away 8.6 s later (`ep06-coda.py`). The scene runs 28 s longer than v6.

`scene-ep06-v10.mp3` (25 Dec, Ian: "jumping over the wall, why is there a sound of water pouring"): the bottle clink at Benvolio and Mercutio's entrance (BSB 0230, which runs on into a pour) taken out; the dead-silent gap under the stage direction (Romeo's climb) filled with the scene's own night, and a soft landing in the grass a few paces off (BSB 2452, low-passed); rebuilt from v4 by `ep06-nolaughs.py` with LEAP=1, then `ep06-coda.py` (the coach ending unchanged).

`scene-ep06-v11.mp3` (25 Dec, Ian: "the female voices sound boomy and ethereal… they should sound like normal humans, talking and laughing as the coach stops"): the ladies now in open air (dry, a near wall and the coach side, a little air loss for the middle distance — no hall tail); the two laugh together (voice-sampler run 51770380881, `rj-ii1-ladies-laugh.json`, takes 02 and 05); the coach leaves 5 s later; built by `ep06-coda.py` on the v10 base.

`scene-ep12-v1.mp3` (25 Dec): III.1 baked whole by `ep12-build.py` from the archive's own takes (fetch_voice.js, cache only). Guitar: FreePats Spanish classical guitar (CC0, freepats.zenvoid.org), phrases and strums built note by note in `ep12-flamenco.py`. Drums: VSCO 2 CE and VSCO 1 percussion (snare side-stick clicks and rimshots, tenor drums, bass drum, timpani, snare taps; CC0); horns and cellos VSCO 2 CE. Swords: the I.1 set (real draws, clashes cut short). BigSoundBank (CC0): cicadas 3002, old dog barking 2353, thunder 3113/3114/3115/2718, church bell 0830, barn door 0538, fast steps on concrete 1318, body fall 2452, protest crowds 2980/2982/3382 (grains, no words); library horses (walk, halt, snort).

`scene-ep12-v2.mp3` (25 Dec, Ian: "I have a mind to have the duel in the rain"): v1 plus the rain — BigSoundBank (CC0) summer storm on a terrace 1019, heavy rain 0124, big drops on puddles and concrete 1290/1289: first drops as the thunder rolls in over Romeo alone, a downpour through the second duel and the citizens, easing under the Prince.

`scene-ep13-v1.mp3` (25 Dec): III.2 baked whole by `ep13-build.py` from the archive's own takes (all 41 pieces transcription-checked). Score: `score-lovers.mp3` (this production's), VSCO 2 CE strings (violin and cello sustains and tremolos; CC0). Room: `chamber.mp3`; BigSoundBank (CC0) drops 1290/1289 and thunder 3113/3114; library steps, door, rope, swifts at dusk, the passing bell.

`scene-ep14-v1.mp3` (25 Dec): III.3 baked whole by `ep14-build.py` from the archive's own takes (transcription-checked) and the recorded cues 38 and 44. Score: `score-lovers.mp3`, VSCO 2 CE strings (CC0). Room: `cell.mp3`, `garden-night.mp3`; this production's `knock.mp3` and sword draws; library owl, steps, creak, door open and close, church bell.

`scene-ep15-v1.mp3` (25 Dec): III.4 baked whole by `ep15-build.py` from the archive's own takes (all 12 pieces transcription-checked). Score: VSCO 2 CE strings (violin, viola and cello sustains, cello tremolo; CC0), an original pavane in D minor. Room: `chamber.mp3`; BigSoundBank (CC0) fireplace 2855, drops 1290/1289, rain 1019, dog 2353; library steps, door close, creak, church bell.

`scene-ep16-v1.mp3` (25 Dec): III.5 baked whole by `ep16-build.py` from the archive's own takes (all 87 pieces transcription-checked), the recorded cues 16 and 66, and Romeo's seven lines in the new voice (Puck; voice-sampler sheet `rj-romeo-iii5.json`, run 51875442857). Score: `score-lovers.mp3`, VSCO 2 CE strings, solo violin and timpani (CC0), III.4's pavane. Room: this production's `dawn.mp3`, `chamber.mp3`; BigSoundBank (CC0) birds waking 1906, common nightingale 3086/3088, cockerel 0955; library steps, doors, church bell.

`scene-ep17-v1.mp3` (25 Dec): IV.1 baked whole by `ep17-build.py` from the archive's own takes (all 52 pieces transcription-checked). Score: `score-lovers.mp3`, VSCO 2 CE strings (CC0), III.4's pavane. Room: `cell.mp3`, `dawn.mp3`; BigSoundBank (CC0) cockerel 0955; library steps, doors, creak, church bell.

`scene-ep18-v1.mp3` (25 Dec): IV.2 baked whole by `ep18-build.py` from the archive's own takes (all 28 transcription-checked). Score: VSCO 2 CE strings (CC0), III.4's pavane in D major. Room: `chamber.mp3`; BigSoundBank (CC0) fireplace 2855, cups and spoons 1192/1194, plates 1643/1646; library steps, doors, church bell.

`scene-ep19-v1.mp3` (25 Dec): IV.3 baked whole by `ep19-build.py` from the archive's own takes (transcription-checked) and the recorded soliloquy seam (cue 11). Score: `score-lovers.mp3`, VSCO 2 CE strings and bass drum heartbeat (CC0). Room: `chamber.mp3`; library owl, steps, doors, church bell.

`scene-ep20-v1.mp3` (25 Dec): IV.4 baked whole by `ep20-build.py` from the archive's own takes (transcription-checked) and the recorded cue 21. Music: VSCO 2 CE flute and cello (CC0), FreePats Spanish classical guitar as the lute (CC0), III.4's pavane. Room: `chamber.mp3`; BigSoundBank (CC0) fireplace 2855, cups 1192/1194, wood 0536/1025, cockerel 0955, birds waking 1906; library steps, church bell.

`scene-ep21-v1.mp3` (25 Dec): IV.5 baked whole by `ep21-build.py` from the archive's own takes (transcription-checked) and the recorded cue 16. Score: VSCO 2 CE strings and flute (CC0), FreePats guitar as the lute (CC0), the pavane. Room: `chamber.mp3`, `dawn.mp3`, this production's `passing-bell.mp3`; BigSoundBank (CC0) cups 1192; library steps, doors.

`scene-ep22-v1.mp3` (25 Dec): V.1 baked whole by `ep22-build.py` from the archive's own takes (transcription-checked) and Romeo's ten lines in the new voice (voice-sampler sheet `rj-romeo-v1.json`, run 51895756052; his cue 14 replaces the old recorded seam). Score: `score-lovers.mp3`, VSCO 2 CE strings (CC0). Room: this production's `verona.mp3`; BigSoundBank (CC0) market 2728, horses 0610/0611, neigh 0284, coins 0193, dog 2353; library steps, creak, doors, church bell.

`scene-ep23-v2.mp3` (25 Dec): V.2 baked whole by `ep23-build.py` from the archive's own takes (transcription-checked) and the recorded cue 6. Score: VSCO 2 CE strings (CC0). Room: `cell.mp3`, `garden-night.mp3`; this production's `knock.mp3`; BigSoundBank (CC0) iron bar 0234; library owl, steps, creak, doors, church bell.

`scene-ep24-v1.mp3` (26 Dec): V.3 baked whole by `ep24-build.py` from the archive's own takes (transcription-checked), Romeo's nine lines in the new voice (voice-sampler sheet `rj-romeo-v3.json`, run 51899461376) and the recorded cue 45. Score: `score-lovers.mp3`, VSCO 2 CE strings, solo violin and timpani (CC0). Room: `garden-night.mp3`, this production's `passing-bell.mp3`, `dawn.mp3`, sword draws and clashes; BigSoundBank (CC0) torch 3322, iron bar 0234, drips 1289/1290, falls 2452, crowd 2980/2982, birds 1906; library owl, steps, creak, door, horses.

`scene-ep24-v2.mp3` (26 Dec): V.3 as v1, then the curtain call baked by `finale-build.py` — the I.5 band and tune (`ep05-party-song.py`; VSCO 2 CE, CC0), our own Karplus-Strong guitars (Mercutio's solo; Romeo's 12-string, octave-doubled low courses); voices through the voice sampler (`rj-finale.json`: Romeo/Puck, the Prince, Shakespeare's Latin count-in and Prologue rap, Mercutio's bridge; the hook and the crowd's 'Oh!' from I.5). BigSoundBank (CC0): bell 3446 (resampled lower), peals 0829 0994, fireworks 0831 (the I.1 rockets, from 40 s), crowd 3515, cheering 0019 2479, applause 2363 0237, stadium 1048 1049, horses 0610 0611 1852 1853, wheels 1316, neighs 0284 0460; the October whistles (scene-ep01-v1); library horses.

`scene-ep02-v5.mp3` (27 Dec 2026): I.2 from "Not mad, but bound" (cue 18) to the end rebuilt by `ep02-oneroom.py` — Ian heard mismatched rooms, paper rustling and repeating sounds left by the 21 Dec splices. Fresh takes of Romeo (Fenrir), Benvolio (Achird) and the servant (Charon) from `tools/sampler/rj-i2-servant-room.json` and `rj-i2-servant-room-b.json`, one street placement for all; bed `verona.mp3` (this production's); BigSoundBank (CC0) 1250 newspaper (the list, taken and given back) and 1318 footsteps (the servant goes off). v4 kept up to cue 18.

`scene-ep04-v14.mp3` (27 Dec 2026): I.4 rebuilt by `ep04-oneroom.py` — Ian heard a repeating fabric-rustle noise ("you have dancing shoes") and skipping and clipping ("Peace, peace, Mercutio"), left by the 21–23 Dec splices. Every spoken line freshly taken: Romeo (Fenrir) and Benvolio (Achird) from `tools/sampler/rj-i4-oneroom.json`, Mercutio (Charon, his ledger style) from `rj-i4-mercutio.json`; one street placement and one level for all. The street (library `rome_night`, `horse_walk_up`, `horses_halt`, `horses_start`, `cart`, `horse_snort`, passers-by from `tavern`), the torches (BigSoundBank CC0 1341, 3322, 0458, 0495, 0460, 1603, 3446, 0376) and the band through the walls (`feast.mp3`) laid once, on the words. The band's three cut-ins are v13's, unchanged.

`scene-ep03-v3.mp3`, `scene-ep10-v2.mp3` (27 Dec 2026, `dupfix-27dec.py`, found by a scan of every scene before animation): I.3 — Lady Capulet's "Speak briefly, can you like of Paris' love?" restored in her ledger voice (Despina; `tools/sampler/rj-i3-ladycap-28.json`), matched to her cue 26; the Nurse's line had played twice in its place. II.5 — the second copy of Juliet's "No, no: but all this did I know before…" cut (8.1 s); marks after it moved.

`scene-ep01-v28.mp3` (28 Dec 2026, `ep01-flashbang.py`): v27 with a flash-bang at the biggest air burst of the Prince's volley (369.2 s): the scene muffled (a low-pass opening from 350 Hz over 5.5 s, −7 dB recovering) and a two-tone 6 kHz ring decaying over ~6 s. Synthesised; nothing else changed. The picture with it: `ep01-s-rockets-tower-2-fb.mp4` (the Veo Lite volley, a white flash on the burst, then a slow-motion replay).
`scene-ep01-v29.mp3` (28 Dec 2026): as v28 with a second, shorter flash-bang on the first launch boom after "seek a foe" (366.5 s; muffled 2.6 s, ring 2.8 s). Picture: `ep01-s-rockets-tower-2-fb2.mp4` (two white flashes, then the slow-motion replay).

## I.4 · v16 (28 Dec 2026)
`scene-ep04-v16.mp3` (`sound/ep04-v16.py`, built on v14): the dream song played whole, once, at the end of the scene after "Strike, drum." — the refrain and verse 1 re-rendered from the song's own parts (`ep04-dreamsong.py`'s build(), same takes and band, VSCO 2 CE CC0), then cut-in C as it was; the street before it plays without music. Mercutio's Queen Mab speech: the original take (as in v13) restored in place of v14's fresh take. (v15, the refrain and verse 1 joined in their old place, was uploaded but never placed.)

## I.4 · v17 (28 Dec 2026)
`scene-ep04-v17.mp3` (`sound/ep04-v17.py`): as v16, with the original recording (v13) from "I dreamt a dream tonight" through Queen Mab to "women of good carriage", Romeo and Mercutio as they were there, so Mercutio's voice no longer changes just before the speech.

## I.4 · v18 (28 Dec 2026)
`scene-ep04-v18.mp3` (`sound/ep04-v18.py`): as v17, with Mercutio's "True, I talk of dreams" speech in the original take (v13), placed after v14's clean "Peace, peace, Mercutio".

## I.4 · v19 (28 Dec 2026)
`scene-ep04-v19.mp3` (`sound/ep04-v19.py`): v18 with the looped room scraps (old splice patches) in two silences of the restored exchange replaced by the original street's own quiet moments from inside Queen Mab, each used once. Same timing and marks as v18.

## I.1 · v30 (28 Dec 2026) — the wall fight's steel
`scene-ep01-v30.mp3` (`sound/ep01-wallclash.py`): v29 plus a strike on every meeting of the blades in the wall fight clip (Veo takes 2 and 4 back to back, `art/ep01-c-benvolio-parry-1-b.mp4`): real recorded clashes, parries, beats, a bind and fast whips (Freesound, courter, "Sword Clashes (Assorted)", CC0 — the fencing game's `rj-game-*`), each cut to its impact so nothing rings, pitched a little differently each time, a few paces off with stone reflections.
`scene-ep01-v31.mp3` (28 Dec 2026, Ian: "no stand in the middle"): take 2 cut at 3.1 s straight into take 4 (`art/ep01-c-benvolio-parry-1-c.mp4`); take 4's strikes moved up 2.9 s (`ep01-wallclash.py v29.mp3 <dir> out.mp3 3.1`).

## The album: "Heartless Hinds" effects, 28 Dec 2026 (`album/fakebook/fx.py`)
Ian: swords unsheathed and slicing the air, the storm bursting before Romeo and again on "let the storm in", light rain and tolling bells at the end, bells after "that's a kill". Draws: `rj-sword-draw-a/b-v1` (Freesound CC0, credited above). Blades through the air: BigSoundBank (CC0) 0128, 1795, 1796, 1797. Rain: BigSoundBank (CC0) 1019, 1289. Thunder: library `thunder`, `thunder_crash`, `thunder_far`. Bell: library `toll` (A Christmas Carol), dropped a fourth to A minor.

## I.4 · v20 (28 Dec 2026)
`scene-ep04-v20.mp3` (`sound/ep04-snare.py`): v19 plus a light, rapid snare roll (VSCO 1 Percussion OldSnare pp/p, CC0) over the hiccup at the join of verse 1 into verse 2 of the dream song, before "She rides across the soldier's neck". Same timing and marks.

## I.4 · v21 (28 Dec 2026)
`scene-ep04-v21.mp3` (`sound/ep04-flourish.py`): v19 plus a quick rising E-minor run on the song's own synthesized nylon guitar, landing on an Em strum, over the hiccup before "She rides across the soldier's neck" (replaces v20's snare roll). Same timing and marks.

## III.1 v3 (29 Dec 2026)
- Sword clashes, parries, beats, binds, fast whips, thrust: Freesound, courter, CC0 (the I.1 set, rj-game-*).
- Thunderclaps: BigSoundBank CC0 3115, 3114. Sword falling on the stones: BigSoundBank CC0 1774 (a steel bar falling).
- The biggest strike (v4): *Storm thunderbolts* (stephan, PD — the Dracula thunder) with the library's thunder crash (sounds/oneshot/thunder_crash).

## III.1 v6 (29 Dec 2026)
- scene-ep12-v6.mp3: v2 → ep12-lift.py → ep12-steel.py (v6) → ep12-beat.py → ep12-storm.py (v6). No new sources: the I.1 steel (rj-game-*, Freesound courter, CC0), the Dracula thunderbolt (PD, stephan), BigSoundBank CC0 3114/3115 (thunder) and 1774 (a sword dropped on the ground, used for Tybalt's rapier).

## III.1 v7 (29 Dec 2026)
- scene-ep12-v7.mp3: v6 → ep12-hinds.py. Heartless Hinds band track (our own song for the band R&J, Rhyme Studio); VSCO 2 CE timpani rolls and VSCO 1 marching snare (CC0); heavy rain BigSoundBank 0124 (CC0); the I.1 steel and the Dracula thunderbolt as before.
- scene-ep12-v8.mp3: v7 → ep12-aftermath.py. Alarm bells and cannon from our sound library (sounds/oneshot); crowd BigSoundBank 3515 and fireworks 0831 (CC0); Heartless Hinds band (rain section).

## II.2 · scene-ep07-v4.mp3 (30 Dec 2026)
v3 with Juliet's song "In the Garden" (take 1) set after Romeo's "He jests at scars that never felt a wound." — C. Austin Miles, 1912 (public domain), harp and strings from VSCO 2 CE (CC0), Ian's spoken lines; the nightingale (BigSoundBank 3086–3088), wind and creaking wood (1051), chimes (2087, 2088), the creaking door (3206) and the breeze (0659), all BigSoundBank (CC0). The song sits 5.2 dB under its fake-book mix, so her spoken lines match her dialogue in the scene. Built in rhyme-studio/in-the-garden (build.py, place.py, tune_to_melody.py, end.py, fakebook/mixdown.py).

`scene-ep05-v28.mp3` (30 Dec): over v27 (`ep05-quarrel-lift.py`) — Capulet lifted ~5 dB through "He shall be endured" and "You are a saucy boy… Cheerily, my hearts" (voice band only, gated by his speech; the cello and kick under him left as they were), Tybalt untouched (Ian: the uncle too weak beside his I.1 voice); the slap on "Be quiet, or—" as a real crack at the voices' plane, BigSoundBank CC0 0597, with Tybalt's fall (2454) and the cup (0247) raised (Ian: the slap hardly audible).

`scene-ep05-v29.mp3` (30 Dec): over v28 (`ep05-corridor-voices.py`) — under the sonnet in the corridor ("If I profane" to "You kiss by the book") the hall's voices below, which read as the quarrel going on (Ian: a nice effect, keep it, but turn the voices down and keep the muffled music the same), lowered ~8 dB in the pauses between the lovers' words; the band's repeating groove separated out (librosa REPET-SIM) and kept exactly; nothing changed under their words.

`scene-ep12-v10.mp3` (31 Dec): over v9 (`ep12-hinds-carriage.py`) — Ian: Heartless Hinds in the background while Tybalt's carriage scene runs under Benvolio and Mercutio's talk of heat and quarrelling (24.5–137.4 s): the band track only (our own song, Rhyme Studio), from the carriage — far off, nearer as it passes, easing as it goes, near again on the horses and Tybalt, stopping as "Enter Tybalt" is read; the carriage's horses and wheels (library horse-come-go, cart) with it, all well under the voices.

`scene-ep12-v11.mp3` (31 Dec): as v10, Heartless Hinds from the carriage ~8 dB louder, nearer when far off and dipping less under the voices (Ian: still very low).

`scene-ep12-v12.mp3` (31 Dec): over v11 (`ep12-prince.py`) — Ian: the Prince weak and dry, the crowd's murmur low. The Prince's four speeches lifted ~4 dB with the square's stone reflections and a ~1.6 s tail; a murmur of townsfolk from "Enter Citizens" to the end (BigSoundBank CC0 3515, 2968–2970, cut into shuffled grains, low-passed, no words), swelling at his entrance, hushed while he speaks, stirring under the others.

`scene-ep12-v13.mp3` (31 Dec): as v12, the crowd's murmur pulled down (-34 dBFS at full swell, ducking 10 dB under any words, kept below 1 kHz) — Ian: after the crowd shows up the dialogue was hard to hear. The Prince's lift and reverb unchanged.

`scene-ep07-v5.mp3` (31 Dec): over v4 (`ep07-garden-approach.py`) — Ian: time between Romeo's "He jests at scars" and Juliet's song, Romeo stumbling through the garden. 18 s opened at 7.25 s: night insects (BigSoundBank CC0 0425/0426) that stop at the clatter; slow steps in the grass (1253), twigs (1299, 1301), a metal pail kicked over (0543) and a half stumble (2455), a dog far off (2954), a roof tile sliding and smashing (1022, 1645); the song's own harp (In the Garden, harp solo bars 34–37) floating out of the house, far and muffled, handing over to the song. Marks after 7.25 s +18 s.

`scene-ep07-v6.mp3` (31 Dec): as v5, the song fades in — -12 dB at its first note to full over 6 s, full as Juliet begins; the harp from the house meets it at that level (Ian).

`scene-ep07-v7.mp3` (31 Dec): over v6 (`ep07-verse-twice.py`) — Ian: repeat the first verse, and the chorus as well. Juliet sings verse and refrain twice (the second pass laid in on the bar after the first refrain, 41.74 s), then the ringing chord into the spoken rhyme as before; the song is now about 2:44. Marks after 71.23 s +41.74 s.

`scene-ep07-v8.mp3` (31 Dec): over v7 (`ep07-new-couplets.py`) — Ian's new spoken lines for In the Garden take 1 ("By my own self I swear before the envious moon… to thee I sing, and wait for your warm arms"), Juliet (sampler rj-garden-5, takes 3 and 4) over six bars of the band's own groove (bars 24–26, 28–30) laid in after "…my breath on the air", before "Romeo, Romeo, my love, can you hear?"; the fake book's room on her voice. Marks after 147.86 s +15.65 s.

## scene-ep07-v9.mp3 (31 Dec 2026) — II.2, the band practising on a rooftop
v8 plus, from Juliet's return to the end of the scene, a band on a neighbouring roof practising In the Garden (C. Austin Miles, 1912, public domain; the hymn's four parts from the Timeless Truths MusicXML). No harp (Ian). Fiddle = VSCO 2 CE solo violin arco; lute = VSCO 2 CE solo violin and cello pizzicato; viol = VSCO 2 CE cello section; frame drum = VSCO 2 CE conga, low-passed (all CC0). Built by `ep07-rooftop-band.py`.

## scene-ep07-v10.mp3 (31 Dec 2026) — II.2, the band's tail
v8 plus the rooftop band as in v9, but the last run plays the whole song as Romeo leaves (verse under his last lines, refrain alone after his exit, a final rolled A-flat chord); the scene runs to 946 s (was 921.8). Same VSCO 2 CE sources (CC0). `ep07-rooftop-band.py`.

- II.6 (scene-ep11-v2): Berlin Staats- und Domchor, "Mass in the Eighth Mode (Missa octavi toni)", recorded 1926 — Internet Archive item 78_mass-in-the-eighth-mode-octavi-toni_berlin-staats-und-domchor. A 1926 sound recording, public domain in the US since 1 Jan 2027. Cleaned of surface noise, placed far off in a stone church under the scene (Ian, 1 Jan 2027: "boys choir… latin").
`scene-ep10-v3.mp3` (1 Jan 2027, `ep10-zeno.py`; Ian: "meet me at zeno this needs to go in … lay a few images into the splice, before and after … fade in the sound and fade out"): II.5 unchanged to Juliet's exit, then a 12 s bridge (garden birds from `quo-vadis/site/sound/garden-v2.mp3`, thunder far off and rain from the song's own effects), "Meet Me at Zeno" whole at 309–525 s (master mix v2, −5.9 dB, 4 s in, 11 s out), then the birds after the storm and one far bell into II.6. Cue 25's mark is 296.5.

`scene-ep12-v14.mp3` (2 Jan 2027): over v13 (`ep12-tybalt-entrance.py`) — Ian: the music should build before Tybalt's entrance, snare drums on "here comes the Capulets", and Tybalt entering with snare drums and a guitar flourish. Heartless Hinds / Prince of Cats from the carriage (our own band track) swells in phase over v11's layer from ~112 s (+9 dB by "Enter Tybalt") and no longer stops there; the Capulet snares (our rj-corps-march hits, VSCO 1 marching snare and VSCO 2 CE Snare2, BDrum, timpani as tenor; CC0) roll in on "here comes the Capulets" and play a cadence on the band's beat, approaching; a picked run and a rasgueado on A minor (FreePats Spanish classical guitar, CC0) with a flam accent from both snares in the gap after "By my heel, I care not" (148.0 s); band and drums fall away before "Follow me close". Nothing outside 110–152 s changes.

`scene-ep12-v15.mp3` (2 Jan 2027): over v14 (`ep12-menace-major.py`) — Ian: menacing from Tybalt's entrance until Romeo enters, then a major key until the Mercutio–Tybalt fight. Music already in the production only: the dread score (Dracula score-dread, the production's dread key) from "Follow me close" to "Enter Romeo"; the lovers' theme (score-lovers, F major) from Romeo's entrance, thinning over "O calm, dishonourable, vile submission" and gone by Mercutio's draw. Kept back as underscore with a little of the square's air, softened above 6 kHz, dipping 4 dB under the words. Nothing outside 148–292 s changes.

`scene-ep01-v32.mp3` (2 Jan 2027): over v31 (`score-under.py`, plan `score-plans/ep01-v32.json`) — Ian 2 Jan 2027: fill with score. The sorrow music (sounds/score/mood_sorrow) from Montague's 'Who set this ancient quarrel new abroach?' through Benvolio's account and Romeo's melancholy ('makes himself an artificial night'), easing out as Romeo comes on. Music already in the production only (the score, the library and the band's own instrumentals), kept in the scene's air and dipping under every line; nothing else in the scene changes.
`scene-ep02-v6.mp3` (2 Jan 2027): over v5 (`score-under.py`, plan `score-plans/ep02-v6.json`) — Ian 2 Jan 2027: fill with score. After the yard band has gone, the light flute (sounds/score/flute_drift) under Romeo and Benvolio, the servant's guest list and the plan to go to the feast. Music already in the production only (the score, the library and the band's own instrumentals), kept in the scene's air and dipping under every line; nothing else in the scene changes.
`scene-ep03-v4.mp3` (2 Jan 2027): over v3 (`score-under.py`, plan `score-plans/ep03-v4.json`) — Ian 2 Jan 2027: fill with score. The light flute (sounds/score/flute_drift) under Lady Capulet and the Nurse's long story, easing out as the lovers' theme begins to grow from 'I look to like'. Music already in the production only (the score, the library and the band's own instrumentals), kept in the scene's air and dipping under every line; nothing else in the scene changes.
`scene-ep04-v22.mp3` (2 Jan 2027): over v21 (`score-under.py`, plan `score-plans/ep04-v22.json`) — Ian 2 Jan 2027: fill with score. The I Dreamt a Dream instrumental (the band's own song 'after Mercutio') under 'I dreamt a dream tonight' and the whole Queen Mab speech, easing out on 'Peace, peace, Mercutio'. Music already in the production only (the score, the library and the band's own instrumentals), kept in the scene's air and dipping under every line; nothing else in the scene changes.
`scene-ep07-v11.mp3` (2 Jan 2027): over v10 (`score-under.py`, plan `score-plans/ep07-v11.json`) — Ian 2 Jan 2027: fill with score. The lovers' theme (score-lovers) under the parting, from 'Sweet, good night' through 'My bounty is as boundless as the sea' to 'A thousand times good night', where the scene was almost silent. Music already in the production only (the score, the library and the band's own instrumentals), kept in the scene's air and dipping under every line; nothing else in the scene changes.
`scene-ep08-v2.mp3` (2 Jan 2027): over v1 (`score-under.py`, plan `score-plans/ep08-v2.json`) — Ian 2 Jan 2027: fill with score. The In the Garden instrumental (harp, flute, cello; the band's own) under the Friar in his garden at dawn and through Romeo's news, kept back in the garden air. Music already in the production only (the score, the library and the band's own instrumentals), kept in the scene's air and dipping under every line; nothing else in the scene changes.
`scene-ep09-v4.mp3` (2 Jan 2027): over v3 (`score-under.py`, plan `score-plans/ep09-v4.json`) — Ian 2 Jan 2027: fill with score; present the snare drums. The Capulet corps (Fortune's Fool instrumental, its corps-only sections) under the talk of Tybalt's letter and Mercutio's 'More than Prince of Cats… keeps time, distance and proportion'; the light flute under Romeo's wit and the Nurse's teasing; the Star-Crossed Lover instrumental under the wedding plan. Music already in the production only (the score, the library and the band's own instrumentals), kept in the scene's air and dipping under every line; nothing else in the scene changes.
`scene-ep10-v4.mp3` (2 Jan 2027): over v3 (`score-under.py`, plan `score-plans/ep10-v4.json`) — Ian 2 Jan 2027: fill with score. The In the Garden instrumental's later verse (cello and violin; the band's own) under Juliet waiting in the garden and the Nurse's teasing, easing out before Meet Me at Zeno comes in after her exit. Music already in the production only (the score, the library and the band's own instrumentals), kept in the scene's air and dipping under every line; nothing else in the scene changes.

`scene-ep12-v16.mp3` (2 Jan 2027): over v15 (`ep12-rat-catcher.py`) — Ian: strings and quick snare hits on "Tybalt, you rat-catcher, will you walk?", snare hits spread into the fight, the drums heightened ("this is what the drum corps is for"). The dark strings of the Fortune's Fool instrumental (our own) swell under the line and stay taut to the fight; the Capulet corps (rj-corps-march, VSCO 1/2 CE snares, tenors, bass; CC0): flams on "Tybalt", "rat-catcher", "walk?", punctuation through "Good King of Cats", a roll on "I am for you" and into the fight, then a full cadence locked to the fight's own 123 bpm beat, growing, dipping under Romeo's lines, last accent before Tybalt's thrust and silence as before. Nothing outside 289–362 s changes.

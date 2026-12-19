# A Christmas Carol — sound sources

Built by `build-carol.py`. Instruments from **Versilian Studios, VSCO 2
Community Edition** (CC0; credit gladly given: *orchestral samples by
Versilian Studios, recorded by Sam Gossner and Simon Dalzell*). The tune
*God Rest Ye Merry, Gentlemen* is traditional and in the public domain.

| file | made from | licence |
|---|---|---|
| `score-carol.mp3` | *God Rest Ye Merry, Gentlemen*, flute over cellos, violas and upright piano | CC0 / PD tune |
| `score-carol-morning.mp3` | the same, on violins, with glockenspiel bells | CC0 / PD tune |
| `keyhole-carol.mp3` | the first line alone, on the flute | CC0 / PD tune |
| `score-past.mp3` | VSCO 2 CE glockenspiel as a music box, with far strings | CC0 |
| `fezziwig-dance.mp3` | a country dance in D, violins and piano (composed here) | CC0 |
| `house-bells.mp3`, `chime.mp3`, `toll.mp3` | synthesized bells | synthesized |

Borrowed from Dracula by URL (see `dracula/sound/SOURCES.md`): the City room,
the hearth, the wind, the chains, the cellar door, the steps on the stair, the
church bells, the warm pastoral, the dread, and the far piano.

## Stave One — the richer layer (12 Oct 2026)

Built by `build_stave1.py` from BigSoundBank recordings (CC0, site-wide licence; `https://bigsoundbank.com/UPLOAD/mp3/NNNN.mp3`), processed (filtered, placed in a room, looped):

| file | from |
|---|---|
| `bed-counting-house.mp3` | 0031 fireplace, 1567 grandfather clock ticking, 0979 horses in the street (muffled) |
| `bed-street-fog.mp3` | 0979 horses in the street, 3515 crowd, 0030 fireplace (the brazier) |
| `bed-tavern.mp3` | 0480 bar atmosphere, 0031 fireplace |
| `bed-yard.mp3` | 0979 horses in the street, far off |
| `bed-chambers.mp3` | 0030 fireplace, 1567 clock |
| `door-bell.mp3` | 3205 creaking door, 3588 shop bell |
| `door-close.mp3` | 1704 apartment door closing |
| `poke-fire.mp3`, `flame-leap.mp3` | 3322 fire foley |
| `ruler.mp3` | 0095 knock |
| `run-off.mp3`, `boys-slide.mp3` | 1318 fast steps, 1660 laughter of children |
| `stool.mp3` | 0666 chair |
| `snuff.mp3` | 1103 breath |
| `key-lock.mp3` | 2425 keys and lock |
| `door-bang.mp3` | 0103 door slamming |
| `double-lock.mp3` | 0378 lock and big key |
| `window.mp3` | 0039 window |
| `lament.mp3` | 3515 crowd, slowed to a moan and smeared far off |

## Stave Two rooms and the ponies (8 Dec 2026), all BigSoundBank CC0
| file | from |
|---|---|
| `bed-winter-fields-v1.mp3` | 0222 birds waking (1 March, country), 0659 wind in a tree, 3462–3465 carrion crows |
| `bed-schoolroom-v1.mp3` | 0030 fireplace (hearth closed), 1384 drops of water (thinned, outside), 1051 wind and tree squeaks |
| `bed-warehouse-hearth-v1.mp3` | 2855 fireplace, 1567 grandfather clock |
| `bed-parlour-quiet-v1.mp3` | 0030 fireplace, 0007 clock |
| `bed-family-parlour-v1.mp3` | 2855 fireplace, 1082 children's games (low-passed to the floor above; no words survive) |
| `ponies-v2.mp3` | 0979 horses in the street, 1854 horse walking on a path (quickened to a pony's trot), 0585 bells, 0863 and 1542 neighs |

## Stave Three rooms (9 Dec 2026)
All from BigSoundBank (CC0, https://bigsoundbank.com), mixed in the sandbox (snd/build_s3.py).
- bed-christmas-street-v1.mp3: footsteps in the snow 2890; outside talks 2968/2970 cut into shuffled 0.6–1.8 s grains, low-passed (no words survive, checked with a transcriber); dig with a shovel 1305.
- bed-cratchit-kitchen-v1.mp3: fireplace 0030; boiling water 0149; casserole 2956.
- bed-night-sea-v1.mp3: cliff waves 2570; Dellec cliffs 2564; wind 0659.
- bed-fred-party-v1.mp3: fireplace 2855; restaurant talk 3542/3376 in grains, low-passed; glasses 0471.

## Stave Four rooms (9 Dec 2026)
BigSoundBank (CC0), mixed in snd/build_s4.py.
- bed-exchange-v1.mp3: Hall des Capucins 2562; outside talks 2970 and restaurant talk 3542 in grains, low-passed (no words, checked with a transcriber); concrete footsteps 1318; coin spinning 2697.
- bed-rag-shop-v1.mp3: fireplace 0030; drops of water 1384; creaking 1051.
- hinge-creak-v1.mp3: creaking metallic door 0616.

## 9 Dec 2026: moved to the Media Door
Per the Two Doors rule, the Carol's pictures (art/modern/m1–m5) and every sound file it plays now live on the Media Door (Cloudflare R2), at https://amenti-media.ingram-ian.workers.dev/m/a-christmas-carol/<name>. art.json, sound.json (files.base) and the cue sheets point there; the GitHub copies were removed. The few files left in sound/ are unused leftovers. The licences above still apply.

## Stave Three effects pass (19 Dec 2026) — BigSoundBank, CC0 (https://bigsoundbank.com)
- cratchit-door-v1 — 0377 "Opening and Closing Light Door" (first opening and closing), small room
- children-laugh-v1 — 1660 "Laughter of Children", low-passed, set back
- steps-snow-v1 — 0208 "Footstep in the Snow #1", outside the house, coming nearer
- cups-clink-v1 — 1325, 1326 "Cheers, small wineglass" and 1328 "Cheers, red wine glass #1"
- glass-clink-v1 — 2886 "Clink of glass, Toast #1"
- glasses-cheers-v1 — 1328, 1329, 1330, 1331 "Cheers, red wine glass", 2887 "Clink of glass, Toast #2", 1336 "Cheers, champagne flute #2"
- hand-clap-v1 — 1765 "Applause #1" (one person, the first five claps)
- applause-small-v1 — 3518 "Applause from 40 People #2", low-passed, kept low

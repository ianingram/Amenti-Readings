# A Christmas Carol — art direction

## NEW DIRECTION (8 Dec 2026, Ian): modern dress, Midjourney
Dickens's text stays word for word. The pictures move to **present-day London** — a modern-dress staging, like modern-dress Shakespeare — and are made in **Midjourney** by Ian (one-paste permutation batches of ~10 in Fast mode; Claude writes the prompts, fetches the takes from the Media Door, picks, places). Look: cinematic film still, 35mm, winter, cold blue-grey with warm practical light (lamps, windows, screens). Period details become their modern equivalents — Ian: "a lamp is a lamp, it can be big and outside or small and inside" (gas lamp → street lamp, counting-house → an old City office, link-boys → traffic in the fog, the brazier → workmen's fire drum). Target: the whole book by Christmas. Everything below this section describes the period pictures it replaces.

**Midjourney practice (9 Dec).** One rejected prompt cancels the whole permutation batch ("Batch generation failed due to an error in one of the jobs"), so pastes are 5–7 prompts and these words are kept out: erect, body, binding/bound, sweat, cowering, naked, kiss. Stave One modern went live 9 Dec (75 pictures, art/modern/m1-*.jpg).

**Stave Two (9 Dec): the past is the old man's own past.** Scrooge is seventy now, so the Spirit shows him his real decades: boyhood at a decaying 1960s boarding school in the country (ponies with bells kept), Fan in a red duffel coat; Fezziwig as the jolly boss of a small London firm in the 1970s with an office Christmas party (fiddler on the tall desk, line dances); Belle on a Thames Embankment bench in 1990; Belle's family now. The bedroom scenes and the snuffer are present day. Colour runs warm and luminous for the memories (the Palmer lesson: no brown drab). Plan: storyboard/mj-s2-modern.json.

**Stave Three (9 Dec): painterly.** Ian: "can we go with a more painterly feel for stave three?" Still modern dress and present-day London, but loose oil painting with bold visible brushstrokes in the manner of John Singer Sargent: rich firelight, deep greens and warm amber indoors, snow light outdoors; no --style raw, and "photograph" in --no. The Ghost of Christmas Present stays as Dickens drew him (green fur-bordered robe, holly wreath with icicles, dark curls, empty rusty scabbard, torch), greying as the night goes on. Bob keeps his long white scarf; Tiny Tim has a crutch and a leg brace. The lighthouse, the ship and the miners' cottage stay as they are, simply present-day. Paste 1 is the look test. Plan: storyboard/mj-s3-modern.json.

**The arc of the whole book (Ian, 9 Dec 2026, 3 am): the pictures travel back in time.** "One of the first true time-travel novels… shouldn't the story end back in time… collapsing backward, with fine oil painting and period dress." The medium follows Scrooge's heart, not the calendar: the hard modern man lives in hard modern pictures, and as he thaws the world becomes painted and old, until Stave Five ends in Dickens's own 1843.
| stave | medium | dress |
|---|---|---|
| One | film still, cold | present day |
| Two | warm film, his own decades | 1960s–1990, now |
| Three | loose bright painting (Sargent) | present day |
| Four | dark nocturne painting (Grimshaw's moonlight, fog, gaslight) | drifting back towards Victorian; one or two scenes where the eras overlap (a glass tower in a gaslit window, an old-lettered headstone) so the turn reads as meant |
| Five | fine finished oil painting, frost in gold morning sun | 1843, period dress, the Cratchits and Tiny Tim as Dickens saw them |
Scrooge, Bob and Fred keep the same face description through every stave so they stay recognisable as their clothes change.

**Stave Four look test (9 Dec, evening).** The outdoor nocturnes came out strong: the phantom in fog and gaslight, Scrooge kneeling, the follow. Grimshaw's name pulls in a huge moon and a wet street every time, so the trading-hall scenes came out as streets under a moon, with the phantom holding a phone and the "monstrous chin" drawn as a monster. Fixes: indoor scenes use a separate lamplit-interior style with "no moon"; no "monstrous"; "realistic faces" for crowds; the phantom is never given anything to hold.

**Two more Midjourney rules (9 Dec, evening).** A paste over 4,096 characters is cut off (Midjourney warns under the box), so the style shared by every scene sits outside the braces and only the light goes inside each prompt; pastes are as many as fit, up to 10. Words like "giant" and "monstrous" are drawn literally: the Ghost of Christmas Present is "towering", the moor's stones are "huge".

**Stave Five's hand (Ian, 9 Dec): James Tissot**, in place of Frith: fine, luminous, finished oil, London in 1843, period dress.


Decided with Ian, 8 Dec 2026. The first look test (three looks, the opening of Stave One) was rejected: "no art direction" — centred, evenly lit tableaux that only transcribed the text. This sheet is the direction every picture follows.

## The idea: the Carol told in temperature
Stave One is a world with the warmth drained out — fog, frost, soot and iron; the only warmth is stingy (a single coal, a stub of candle, a coin catching the flame). Each stave lets more warmth in, until Stave Five is full gold morning.

| stave | light |
|---|---|
| One · Marley's Ghost | winter cold: fog, frost, soot, iron; one small flame |
| Two · The First Spirit | soft, remembered, luminous |
| Three · The Second Spirit | full firelight, plenty |
| Four · The Last Spirit | dark and silent; a dying fire |
| Five · The End of It | frost in gold sunlight |

## One hand guides each stave (Ian, 8 Dec: "the same hand should guide each chapter")
Every picture in a stave, indoors and out, is painted in one painter's hand. Stave One: **Atkinson Grimshaw** (approved 8 Dec). The others are to be confirmed; the earlier split below (outdoors / indoors / supernatural, with guests) is superseded.

## Earlier plan (superseded) — the same hands through the whole book
- **Atkinson Grimshaw — everything outdoors**: streets, courts, fog, the house in the yard, the churchyard, Christmas morning in the street.
- **Joseph Wright of Derby — everything indoors by flame**: the counting-house, Marley's chambers, the school, Fezziwig's warehouse, the Cratchits, Old Joe's den, Fred's party. His light carries the warming.
- **J. M. W. Turner — the supernatural and the light**: the Spirits' glow, the flights through the air, visions dissolving into one another; the sun through the window in Stave Five.

Guests, one or two pictures each, for each stave's strangest moment:
- One: none — Fuseli was tried and dropped (Ian, 8 Dec: "too abstract").
- Two: **David Wilkie** — Fezziwig's ball.
- Three: **Francisco Goya** — Ignorance and Want.
- Four: **Arnold Böcklin** — the Phantom and the grave.
- Five: none (Turner's sunrise).

Each beat passes ONE real painting by its painter as the style reference (`sref`, files in `art/ref/style/`, sources in `art/ref/style/SOURCES.md`).

## One palette per stave (Ian, 8 Dec: "too much variety")
Within a stave every picture shares one palette, whoever the painter. Stave One: cold blue-grey fog and soot, the only warm colour small gold pinpoints of flame and lit windows; no yellow fog, no green moonlight. References that pull away from it (Grimshaw's green *Park Row*) are not used.

## The motif: iron
Stave One is built on dead metal — the coffin-nail, the door-nail, the knocker, keys and locks, and Marley's chain of cash-boxes. Introduce it in detail shots so the chain is already known when it comes up the stairs.

## Camera and composition
- Narration (the eulogy, the descriptions) is carried on **detail shots and very far shots** — no people at middle distance.
- **Scrooge's face is held back**: hands, back, a small figure, until the counting-house; then his face from the portrait, by Midjourney (Ian).
- Figures small and off-centre; large areas of dark; light from **one side only**; fog layered for depth; framed through doorways, railings and windows.
- Google draws establishing, far, detail, looking-in-through-a-window shots; never close or medium shots of people (house rule).
- No text anywhere: signs, pages and plates are turned away, in shadow, or cut by the frame.

## Faces
Cast portraits (3:4, Grimshaw's hand) in `art/ref/`: `scrooge.jpg`, `bob.jpg`, `fred.jpg` (8 Dec; Ian: "the faces look authentic"). Marley's face comes from the knocker picture `art/s1-face.jpg`. **Scrooge is clean-shaven** — the model often gives him a white beard; check every picture and repair with a Nano Banana 2.1 edit ("remove the beard"), which keeps everything else.

## Only what is literally there
No figures of speech painted (Ian, 8 Dec, on the "locomotive hearse": "there should not be a hearse or a carriage on the stairs").

## Stave Two hands (8 Dec 2026)
Henry Pether for Scrooge's bedroom (cues 1–58, 270–272); Thomas Webster for the road, the school and Fan (59–143); William Powell Frith for Fezziwig's (144–198); John Everett Millais for Belle (199–269). Portraits in `art/ref/`: spirit, boy, fan, apprentice, fezziwig, mrs-fezziwig, prime, belle.

**Palmer's colour (8 Dec):** Ian found Stave Two "continual brown drab"; the Webster, Frith and Millais pictures were recoloured with Samuel Palmer's luminous colour (golds, ultramarine and violet shadows, emerald, rose), at full strength by his choice, compositions kept. Brown varnish is out for the rest of the book.

**Lesson:** a style image (`sref`) whose subject resembles the shot is copied almost outright: Webster's *Village School* filled the lonely schoolroom with children, Frith's *Merrymaking* put the warehouse under a tree, Millais's *Peace Concluded* came back three times, and an approved take used as an anchor was copied too, doubling Scrooge in his own bed. Use a style image only where its subject differs from the shot; otherwise name the painter in words, keep the face portraits, and stage every shot ("only these people; no other figure"). Mention the Ghost only in shots where it is present, or it appears in all of them.

## Size
Pictures are drawn at the model's own size (1344×768) and cropped 7.5% at the edges. A 2K repaint was tested on the City (8 Dec) and Ian judged it unnecessary: "these images are great, no need for 2k".

## Hand-offs inside a stave
A second English hand may take over a scene. Stave One: Grimshaw from the opening to the counting-house; **Henry Pether** (London moonlight) from the walk home (cue 144) — the tavern, the yard, the knocker, the house. Same palette, now under moonlight.

## Fixed style sentence
In every sheet's `style`; the beat's text names the painter and the shot.

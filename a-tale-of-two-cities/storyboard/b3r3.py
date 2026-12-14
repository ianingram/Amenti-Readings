import json
exec(open('/home/claude/cities/b2r1.py').read().split('S=[')[0])
CA="a careworn barrister of forty with a long lean face, dark eyes and untidy dark hair, clean-shaven, in a dark travelling coat"
DA="a handsome gentleman of thirty with a long lean face, high cheekbones, straight dark brows and dark hair tied back, pale from prison"
LU="a slight pretty young Englishwoman with long golden curls, in a plain dark dress like mourning"
DF="a bull-necked grim Frenchman of forty with short black curly hair, in a red cap of liberty"
MD="a stout dark Frenchwoman of forty-five with a steady cold face, knitting, a red cap on her black hair"
YM="a young dark-eyed French doctor of thirty in a black coat and powdered hair, in 1757"
BR="two haughty French noblemen in rich travelling cloaks, twin brothers alike in face"
N=", wide establishing view, figures small, "
F=lambda p,h: f"a finished oil painting in the manner of {p}, {h}"
S=[
# IX The Game Made (39)
(39,1,"tellsonsnight","The old hotel of Tellsons Bank in the Saint Germain quarter of Paris at night in 1793, one window lit high in the dark facade, the courtyard gate shut, a sentry with a pike"+N+F('Hubert Robert','dark grand architecture, single lit window, small figures')),
(39,3,"nightroom",f"{LO} and {J} waiting in a dim Paris room at night while two men talk low in a dark adjoining room, a crack of candlelight under the door, "+F('Georges de La Tour','single candle, faces glowing out of black, tense stillness')),
(39,27,"jerryrepents",f"{J} standing awkwardly with his battered hat in his hands, confessing with a sheepish face to {LO}, a candle-lit Paris room, "+F('David Wilkie','warm candle glow, comic expressive faces, small interior')),
(39,63,"sob",f"{CA} sitting by a dying fire in a Paris room, his face in shadow and his hand over his eyes, {LO} looking at him in surprise, "+F('Rembrandt','deep warm shadow, one ember glow, heavy impasto')),
(39,134,"lamp",f"{CA} standing alone in the middle of a dark Paris street under a glimmering lamp at night, looking up, a resolute still figure, wet cobbles, "+F('Atkinson Grimshaw','wet gaslit stone, cold blues, one amber lamp')),
(39,152,"resurrection","A lone man walking through the silent streets of Paris at night in 1793, lighted windows above, a church tower against the stars, the city asleep"+N+F('Caspar David Friedrich','solitary figure, cold starlight, vast silence')),
(39,156,"bridge",f"{CA} standing on a stone bridge over the Seine at dawn, listening to the water, the towers of Notre Dame pale in the mist, the river flowing strong and swift, "+F('J. M. W. Turner','dissolving dawn mist, luminous river light, vague towers')),
(39,164,"courtagain",f"{LU} in the crowded Revolutionary Tribunal turning a look of love and courage upon {DA}, who is led in under guard, red caps and pikes all around, "+F('Jacques-Louis David','cold hard light, severe figures, tense crowded room')),
(39,184,"defargespeaks",f"{DF} standing in the witness place of the Revolutionary Tribunal holding up a paper, the judges in feathered hats leaning forward, the gallery hushed, "+F('Jacques-Louis David','cold dramatic light, heroic gesture, severe composition')),
(39,197,"silence",f"A dead silence in the Revolutionary Tribunal, {MA} white and stricken, {DA} looking lovingly at {LU}, the whole court frozen as a paper is read aloud, "+F('Paul Delaroche','theatrical stillness, polished detail, dramatic light')),
# X The Substance of the Shadow (40)
(40,1,"bastille1767","The Bastille in Paris on a winter night in 1767, its eight dark towers rising over the moat under a cold moon, snow on the parapets, a single lit slit window"+N+F('Hubert Robert','vast dark stone architecture, cold moonlight, small figures')),
(40,4,"writing",f"{MA} as a young prisoner writing secretly in a dark Bastille cell with a rusty iron point and soot, by a sliver of light from a high window, 1767, "+F('Georges de La Tour','a faint light in deep blackness, smooth grave face')),
(40,5,"summoned",f"{YM} walking by the Seine on a cloudy moonlit December night in 1757, a fast carriage pulling up beside him, {BR} leaning out of the window, "+F('Atkinson Grimshaw','cold moonlit blues, wet stone, dark river')),
(40,18,"lonelyhouse","A carriage driving through the night past the North Barrier of Paris toward a lonely house in the country, bare trees, a gate locked, moonlight on the fields"+N+F('Georges Michel','dark brooding sky, moonlit fields, sombre tones')),
(40,21,"patient",f"{YM} at the bedside of a feverish delirious young peasant woman in a dim upper room of a lonely house at night, a candle, the brothers watching from the doorway, restrained and tasteful, "+F('Henry Fuseli','theatrical candlelight, pale figures, dark dread')),
(40,43,"boy",f"{YM} kneeling on hay in a dark loft over a stable by lantern light beside a handsome peasant boy of seventeen lying with a cushion under his head, pale and dying, defiant eyes, no blood, "+F('Joseph Wright of Derby','lantern light in darkness, glowing faces, deep shadows')),
(40,70,"curse",f"A dying peasant boy raising himself on the hay in a dark loft, lifting his right hand and pronouncing a curse upon a haughty nobleman standing in the doorway, {YM} supporting him, lantern light, "+F('Francisco Goya','dark scraped blacks, harsh lantern light, fierce emotion')),
(40,99,"gold",f"{YM} at the door of his Paris house in the morning finding a little box with a rouleau of gold left on the step, looking at it with disgust, "+F('Jean-Baptiste-Simeon Chardin','soft grey morning light, quiet surface, still objects')),
(40,102,"marquise",f"A young engaging noblewoman in a grey silk gown visiting {YM} in his study in 1767, holding the hand of a little boy of three, she weeping and pleading, "+F('Jean-Baptiste Greuze','pearly flesh tones, tender sentimental gestures, warm grey shadows')),
(40,112,"seized",f"{YM} seized at night in a dark Paris street by men in black cloaks, a black muffler drawn over his mouth, a carriage waiting, snow falling, "+F('Francisco Goya','dark scraped blacks, menace, rough brushwork')),
(40,115,"verdict","The packed Revolutionary Tribunal erupting in a roar of fury after a letter is read, red caps raised, fists in the air, the judges standing"+N+F('Eugene Delacroix','turbulent brushwork, furious crowd, hot reds')),
# XI Dusk (41)
(41,1,"dusk","The Seine at dusk after the sentence in 1793, the dark mass of the Conciergerie on the island, a red sun going down behind the bridges, a crowd dispersing on the quays"+N+F('Georges Michel','dark brooding dusk sky, silhouettes, sombre earth')),
(41,3,"stricken",f"{LU} fallen senseless in the crowded Tribunal at the sentence, women in red caps looking on, {MA} and {LO} bending over her, the hall emptying, "+F('Paul Delaroche','theatrical stillness, polished detail, dramatic light')),
(41,17,"farewell",f"{DA} holding {LU} in his arms for the last time across a barrier in the empty Tribunal, a guard turning away, {MA} kneeling, dusk light through high windows, "+F('Pierre-Paul Prudhon','soft shadowy modelling, dusky light, tender melancholy')),
(41,26,"carried",f"{CA} carrying the senseless {LU} in his arms down a dark stair to a waiting coach in the dusk, {LO} following with a lantern, "+F('Joseph Wright of Derby','lantern light, deep dusk, tender heroic figure')),
(41,30,"kiss",f"{CA} bending over {LU} lying senseless on a couch and kissing her forehead, a little golden-haired girl watching, a single candle, "+F('Pierre-Paul Prudhon','soft shadowy modelling, candle glow, tender melancholy')),
# XII Darkness (42)
(42,1,"darkparis","Paris at nightfall in the Terror, the streets emptying, the towers of the Conciergerie black against a last green sky, a lone figure crossing a bridge"+N+F('Georges Michel','dark brooding sky, silhouettes, sombre tones')),
(42,13,"chemist",f"{CA} in a small dim chemists shop in Paris at night, a little chemist in spectacles measuring powders into packets on the counter by candlelight, jars on the shelves, "+F('Jean-Baptiste-Simeon Chardin','soft candle glow, quiet humble objects, grainy surface')),
(42,82,"wineshopcarton",f"{CA} sitting alone with a glass at a table in a Paris wine-shop, reading a paper, while {DF}, {MD} and a fierce short woman stare at him startled by his likeness to someone, "+F('Honore Daumier','heavy ink-like shadows, sombre browns, expressive faces')),
(42,91,"prisonwall",f"{CA} walking away in the shadow of a high Paris prison wall at night, swallowed by the dark, one lamp far off, "+F('Atkinson Grimshaw','cold moonlit blues, wet stone, tiny figure')),
(42,110,"lostdoctor",f"{MA} returning at night with a blank lost face, his white hair wild, searching about the room for his shoemakers bench, {CA} and {LO} watching in horror by the fire, "+F('Rembrandt','deep warm shadow, firelight, heavy impasto')),
(42,137,"plan",f"{CA} leaning across a table by candlelight, earnestly telling {LO} his plan, pressing papers into his hand, the old man listening intently, "+F('Georges de La Tour','a single candle, smooth faces glowing out of black')),
(42,159,"farewellwindow",f"{CA} standing alone in a dark Paris street at night looking up at a lighted window, a woman's silhouette behind the curtain, he blesses it and turns away, "+F('Caspar David Friedrich','solitary figure from behind, cold night, one lit window')),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, wounds, nudity, severed heads, corpses, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","")} for e,c,s,p in S]
json.dump({"note":"Book III round 3: chapters IX-XII (ep39-42)","tail":T,"slots":slots},open('/home/claude/cities/mj-b3r3.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b3r3-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Third · Round 3 · Chapters IX–XII","hand":"%d scenes; establishing shots lead; the Doctor's letter told in restrained night scenes"%len(slots),"pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[(p['n'],p['chars']) for p in out])

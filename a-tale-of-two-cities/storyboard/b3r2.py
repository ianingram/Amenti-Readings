import json
exec(open('/home/claude/cities/b2r1.py').read().split('S=[')[0])
CA="a careworn barrister of forty with a long lean face, dark eyes and untidy dark hair, clean-shaven, in a dark travelling coat"
DA="a handsome gentleman of thirty with a long lean face, high cheekbones, straight dark brows, dark eyes and dark hair tied back, pale from prison, in a dark coat"
LU="a slight pretty young Englishwoman with long golden curls, in a plain dark dress like mourning"
PR="a tall wild red-faced Englishwoman of forty-five with a mass of fiery red hair under a tight odd bonnet, in a plain dark dress"
LL="a little golden-haired English girl of seven"
BS="a sly handsome Englishman of fifty in a rough revolutionary carmagnole jacket and red cap, a hooked nose and a too-pleasant smile"
WS="a small grinning French wood-sawyer in a red cap with a saw"
N=", wide establishing view, figures small, "
F=lambda p,h: f"a finished oil painting in the manner of {p}, {h}"
S=[
# V The Wood-Sawyer (35)
(35,1,"seasons","A dark corner of Paris below the high blank wall of La Force prison through the changing seasons of 1793, snow on the cobbles, a little wood-sawyers shed against the wall"+N+F('Georges Michel','dark brooding sky, sombre earth tones, heavy cloud')),
(35,11,"waiting",f"{LU} standing alone in the snow at a street corner below the high wall of a Paris prison, looking up at a small upper window, {LL} holding her hand, cold blue winter light, "+F('Pierre-Paul Prudhon','soft shadowy modelling, cold moonlike light, tender melancholy')),
(35,36,"allweathers",f"{LU} waiting at the same corner in the hot summer sun, wilted, looking up at the prison wall, the street dusty and empty, "+F('Louis-Leopold Boilly','crisp clear light, precise street, quiet figures')),
(35,38,"woodsawyer",f"{WS} cutting firewood outside his tiny shop against a prison wall, grinning at {LU} as she passes, a pile of sawn logs, grey light, "+F('Jean-Baptiste Greuze','muted warm light, expressive faces, worn surfaces')),
(35,41,"carmagnole","Five hundred wild people dancing the Carmagnole through a narrow Paris street in 1793, men and women whirling arm in arm in a frenzy, red caps, a young woman in the middle of the storm of dancers, snow falling"+N+F('Francisco Goya','dark scraped blacks, whirling frantic figures, nightmarish energy')),
(35,63,"news",f"{MA} hurrying through a snowy Paris street at dusk to {LU}, taking her hands with urgent news, the prison wall behind, "+F('Pierre-Paul Prudhon','soft shadowy modelling, cold dusk, tender gestures')),
(35,71,"redsky","A murky red and yellow sky over the Seine at dusk in Paris, mist rising from the river, the bridges and towers dark against it"+N+F('J. M. W. Turner','dissolving smoky light, molten reds and yellows, misty river')),
# VI Triumph (36)
(36,1,"conciergerie","The Conciergerie and the Palais de Justice on the Seine in Paris in 1793, dark Gothic towers against a grey sky, a cart of prisoners on the quay"+N+F('Hubert Robert','grand dark architecture, low grey light, small figures')),
(36,9,"rollcall",f"A gaoler with spectacles reading out the names of the condemned in a crowded vaulted prison hall in Paris, prisoners in faded finery embracing in farewell, {DA} among them, "+F('Hubert Robert','pale ghostly light, vaulted stone, faded elegance')),
(36,13,"tribunal",f"The Revolutionary Tribunal in Paris in 1793, judges in feathered hats on the bench, a jury of rough men in red caps, a packed gallery of women knitting, {DA} standing in the dock, "+F('Jacques-Louis David','cold hard light, severe sculptural figures, crowded tension')),
(36,43,"doctortestifies",f"{MA} speaking passionately to the Revolutionary Tribunal, his white hair streaming, the gallery leaning forward, {DA} in the dock behind him, "+F('Jacques-Louis David','heroic clarity, strong gestures, cold dramatic light')),
(36,45,"acquittal",f"A wild jubilant crowd in the Paris Tribunal embracing {DA} after his acquittal, men in red caps weeping and kissing him, hats thrown in the air, "+F('Louis-Leopold Boilly','crisp lively figures, warm clear light, crowded jubilation')),
(36,49,"chair",f"{DA} carried shoulder high through the streets of Paris in a great chair by a cheering crowd in red caps, a sea of faces and banners, the river beyond, "+F('Eugene Delacroix','turbulent brushwork, surging crowd, red and blue accents')),
(36,51,"reunion",f"{DA} holding {LU} to his heart at the foot of a dark staircase in a Paris courtyard, her golden head turned from the brawling crowd, {MA} standing proud beside them, "+F('Jean-Baptiste Greuze','tender embracing figures, warm pearly light, deep shadow around')),
# VII A Knock at the Door (37)
(37,1,"rue","A narrow Paris street at night in 1793 with the names of inhabitants painted on every door by decree, a lantern hung outside each house, a patrol passing"+N+F('Atkinson Grimshaw','wet gaslit stone, cold blues, amber lantern glow')),
(37,10,"marketing",f"{PR} and {J} going out marketing in a crowded Paris street in 1793, she with a basket on her arm haggling fiercely with a French grocer, he carrying a bag, red caps all around, "+F('Louis-Leopold Boilly','crisp lively figures, clear daylight, comic street types')),
(37,56,"fireside",f"{LU}, {DA}, {MA} and {LL} sitting together by a bright fire in a plain Paris lodging at night, at peace for a moment, warm firelight, "+F('David Wilkie','warm fire glow, finely observed faces, small homely interior')),
(37,79,"knock",f"Four rough men in red caps with sabres and pistols bursting into a Paris lodging at night, {DA} rising from the fire, {LU} clutching her child, {MA} standing turned to stone with a lamp in his hand, "+F('Jacques-Louis David','cold hard light, severe dramatic figures, frozen moment')),
# VIII A Hand at Cards (38)
(38,3,"pontneuf","The Pont-Neuf and the Seine in Paris on a winter evening in 1793, shops and stalls on the bridge, crowds hurrying, lamps being lit"+N+F('Nicolas-Jean-Baptiste Raguenet','precise topography, warm low light, bustling small figures')),
(38,5,"wineshop",f"A smoky Paris wine-shop in 1793, men in red caps playing cards and dominoes, a bare-breasted patriot reading a newspaper aloud, {PR} and {J} entering at the door, "+F('David Wilkie','smoky warm light, crowded tavern, finely observed faces')),
(38,7,"brother",f"{PR} throwing her arms round a sly man in a red cap and carmagnole jacket in a crowded Paris wine-shop, crying out Solomon, the man startled and furious, {J} staring, "+F('Honore Daumier','heavy ink-like shadows, comic expressive faces')),
(38,74,"carton",f"{CA} stepping out of the shadows in a dark Paris street to confront a sly spy in a red cap, {PR} and {J} startled beside them, a single lamp, "+F('Joseph Wright of Derby','lamp light against night, glowing faces, deep shadow')),
(38,96,"lorryfire",f"{LO} sitting before a cheery little log fire in his room at Tellsons in Paris, looking into the flames, a dark window behind him, "+F('Jean-Baptiste-Simeon Chardin','soft fire glow, grainy quiet surface, stillness')),
(38,139,"cards",f"{CA} leaning back with a glass of brandy at a candle-lit table in a Paris room, coolly laying down his case against {BS}, who sits sweating, {LO} watching anxiously, "+F('Georges de La Tour','a single candle, smooth faces glowing out of black, card-game tension')),
(38,217,"jerrycards",f"{J} standing up at a candle-lit table in a Paris room, triumphantly pointing at a sly spy in a red cap, {CA} smiling coldly, {LO} astonished, "+F('David Wilkie','warm candle glow, comic expressive faces')),
(38,232,"proposal",f"{CA} and {BS} alone together in a dark Paris room by a single candle, Carton leaning forward with a quiet proposal, the spy listening, shadows enormous on the wall, "+F('Rembrandt','deep warm shadow, one candle, heavy impasto')),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, severed heads, corpses, nudity, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","").replace("a bare-breasted patriot","a patriot")} for e,c,s,p in S]
json.dump({"note":"Book III round 2: chapters V-VIII (ep35-38)","tail":T,"slots":slots},open('/home/claude/cities/mj-b3r2.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b3r2-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Third · Round 2 · Chapters V–VIII","hand":"%d scenes; each chapter opens on an establishing shot"%len(slots),"pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[(p['n'],p['chars']) for p in out])

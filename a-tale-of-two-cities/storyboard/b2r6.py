import json
exec(open('/home/claude/cities/b2r1.py').read().split('S=[')[0])
PR="a tall wild red-faced Englishwoman of forty with a mass of fiery red hair under a tight odd bonnet, in a plain dark dress"
DF="a bull-necked martial-looking Frenchman of thirty-five with short black curly hair, in a coarse waistcoat with shirtsleeves rolled up"
MD="a stout dark Frenchwoman of forty with a steady watchful face, heavy rings and a red rose in her head-dress"
VG="a short plump fierce Frenchwoman, the Vengeance, with a wild face and a drum"
RM="a small sinewy French road-mender in a blue cap and rags"
GB="a frightened little French postmaster in a nightcap"
N=", wide establishing view, figures small, "
F=lambda p,h: f"a finished oil painting in the manner of {p}, {h}"
S=[
# XXI Echoing Footsteps (27)
(27,1,"echoes","The quiet Soho street corner in 1789 at dusk years later, the brick house under its plane-tree grown taller, lamplight in an upper window, footsteps of passers echoing in the empty corner"+N+F('Thomas Girtin','broad watery washes, soft dusk, quiet massive buildings')),
(27,5,"littlelucie",f"{LU}, a little older, sewing by a window in a warm London parlour while a small golden-haired girl of three plays at her feet, {MA} reading nearby, golden lamplight, "+F('Jean-Baptiste Greuze','pearly flesh tones, tender domestic gestures, warm grey shadows')),
(27,11,"cartonvisit",f"{CA}, older and quieter, sitting by the fire in the Darnay parlour with a small golden-haired child on his knee, Lucie watching from the doorway, warm firelight, "+F('David Wilkie','warm candle glow, finely observed faces, small Dutch-style interior')),
(27,25,"midjuly",f"A sultry night in mid-July 1789 in a London parlour, {LO} come in late from the bank sitting by a dark window with Lucie and her husband, a storm gathering outside, anxious faces, "+F('Joseph Wright of Derby','lamplight against deep night, tense glowing faces')),
(27,53,"saintantoine","The poor quarter of Saint Antoine in Paris on the morning of 14 July 1789, a vast dusky mass of ragged people heaving through the streets, gleams of light on raised blades, smoke over the rooftops"+N+F('Eugene Delacroix','turbulent brushwork, smoke and dust, surging crowd, hot reds')),
(27,55,"whirlpool",f"{DF} at the centre of a roaring crowd outside his wine-shop in Saint Antoine, handing out muskets and powder, {MD} beside him with an axe and a pistol, smoke and shouting, "+F('Jacques-Louis David','heroic sculptural figures, hard light, dramatic gestures')),
(27,69,"bastille","The storming of the Bastille on 14 July 1789, the eight great towers of the fortress wreathed in cannon smoke, the drawbridge, a vast crowd surging across the ditch, fire and smoke"+N+F('Jean-Pierre Houel','panoramic smoke-filled view, brown and golden haze, massed tiny figures')),
(27,77,"cannon",f"{DF} working a cannon in the thick of the fight before the walls of the Bastille, his face blackened with powder, the crowd pressing forward through the smoke, "+F('Theodore Gericault','heroic straining bodies, dark dramatic shadows, rough vigorous paint')),
(27,87,"surrender","The surrender of the Bastille, a white flag on the walls, the drawbridge down, a tide of people pouring into the inner courtyard through the smoke"+N+F('Hubert Robert','golden smoky light, vast stone architecture, small rushing figures')),
(27,105,"vaults",f"{DF} with a torch leading three grim men down a cavernous stone stair into the dark vaults of the Bastille, a turnkey with keys ahead, gloomy dungeon passages, "+F('Giovanni Battista Piranesi','vast dark vaults, deep etched shadows, staircases into gloom')),
(27,108,"northtower",f"A bare stone cell in the North Tower of the Bastille, a small heavily grated window high in the wall, {DF} searching the walls and chimney with a torch, initials carved in the stone, "+F('Rembrandt','one shaft of torchlight, deep warm shadow, heavy impasto')),
(27,141,"seaoffaces","A vast ocean of fierce faces in the streets of Paris after the fall of the Bastille, the crowd bearing released prisoners shoulder high through the smoke, banners and pikes against a red evening sky"+N+F('Eugene Delacroix','turbulent brushwork, red smoky sky, surging crowd')),
# XXII The Sea Still Rises (28)
(28,1,"haggard","Saint Antoine a week after the Bastille fell, a haggard sunny street of tall poor houses hung with tricolour rags, people idling at the wine-shop corner, the broken towers of the fortress on the skyline"+N+F('Jean-Baptiste Greuze','muted warm light, tired figures, worn stone')),
(28,4,"madamewatching",f"{MD} sitting with her arms folded at the door of her wine-shop in the morning heat, contemplating the street, a ragged crowd gathering, "+F('Gustave Courbet','dense dark palette-knife paint, solid real bodies, hard morning light')),
(28,38,"drum",f"{VG} beating a drum through a narrow Paris street, women running out of doorways with knives and sticks, {MD} striding ahead, "+F('Honore Daumier','heavy ink-like shadows, rough expressive outlines, massed moving figures')),
(28,40,"hoteldeville","The Hotel de Ville in Paris in July 1789, an immense furious crowd filling the square before it, smoke and banners, the river beyond"+N+F('Jean-Baptiste Lallemand','clear panoramic light, grand architecture, teeming tiny figures')),
(28,47,"oldprisoner","An old grey-haired prisoner in a ragged coat with a bundle of grass tied on his back, held among a jeering crowd on the steps of the Hotel de Ville, a ray of sun striking down on him, "+F('Francisco Goya','dark scraped blacks, harsh raking light, brutal rough brushwork')),
(28,52,"bakers","Night in Saint Antoine, wailing women and starving children queuing in long lines outside the shuttered bakers shops, a few lanterns, "+F('Jean-Francois Millet','heavy dusk light, weary bowed figures, muted earth colours')),
(28,53,"suppers","Poor families sharing scanty suppers of bread at their doors in a narrow Paris street at night, small fires and lanterns, talk of the day, "+F('Louis Le Nain','sober earth tones, grave still peasant faces, quiet dignity')),
(28,59,"sleeps",f"Saint Antoine asleep at night, the street dark and empty, a drum resting against the wine-shop door, one window lit, "+F('Atkinson Grimshaw','cold moonlit blues, wet cobbles, amber window glow')),
# XXIII Fire Rises (29)
(29,1,"changedvillage","The poor French village with its fountain in 1789, now gaunter than ever, cottages falling to ruin, soldiers on the road, the great chateau still on its hill above"+N+F('Jean-Francois Millet','heavy grey light, bare earth, muted browns')),
(29,7,"roadmender",f"{RM} hammering stones alone by a dusty country road on a hillside under rolling hail-clouds, bars of bright sky breaking through, "+F('Gustave Courbet','dense earthy paint, real labour, broad sky')),
(29,44,"stranger",f"A shaggy-haired giant of a man in wooden shoes and a rough cap, travelling on foot, asleep by a heap of stones on a hillside, {RM} watching him beside the road, stormy sunlight, "+F('Jean-Francois Millet','heavy weighty figures, stormy evening light, muted earth colours')),
(29,52,"windnight","A great dark French chateau among tossing trees at night, a rising wind, four rough shapes gliding across the park toward it, "+F('Caspar David Friedrich','cold silent darkness, black silhouettes of trees, faint moon')),
(29,53,"glowing","A French chateau beginning to glow with a strange light from within its windows at night, flames licking up behind the stone faces, the trees lit red, "+F('Joseph Wright of Derby','fiery glow against deep night, sharp red light, black shadows')),
(29,64,"chateauburning","A great French chateau burning at night, flames roaring from every window, a red-hot wind driving sparks across the park, the stone faces on the walls lit by fire"+N+F('J. M. W. Turner','dissolving fiery light, swirling smoke, molten reds and golds')),
(29,63,"villagelit","A poor French village at night illuminated with candles in every window, villagers ringing the church bell and watching the chateau burn on the hill above"+N+F('Jean-Francois Millet','dark night, small warm candle lights, bowed watching figures')),
(29,67,"gabelle",f"{GB} crouched on the steep roof of his house among the chimney stacks at night, a mob with torches in the street below, a distant chateau burning on the hill, "+F('Francisco Goya','dark scraped blacks, firelight, frantic rough brushwork')),
# XXIV Drawn to the Loadstone Rock (30)
(30,1,"stormsea","The firm earth shaken by an angry ocean: a vast stormy sea battering a rocky coast under black skies, lightning over France in 1792"+N+F('Claude-Joseph Vernet','towering waves, dramatic lightning, tiny ship in peril')),
(30,10,"tellsonsemigres",f"The back room of an old London bank crowded with French emigre noblemen in faded finery, boasting and plotting in 1792, {LO} at his desk among them, "+F('William Powell Frith','crowded detail, clear light, many observed faces')),
(30,11,"lorrydarnay",f"{LO} at his desk in a dark old London bank on a misty afternoon, {DA} leaning on the desk and talking with him in a low voice, fog at the window, "+F('Johann Zoffany','crisp detail, soft grey window light, polished finish')),
(30,49,"stryveremigres",f"{ST} loud among a crowd of French emigres in a bank, holding forth with a heavy fist raised, {DA} listening with a hard face, "+F('Honore Daumier','heavy ink-like shadows, rough expressive caricature')),
(30,50,"letter",f"{LO} holding a soiled unopened letter addressed to Monsieur heretofore the Marquis, the emigres crowding to read the name, {DA} stepping forward, "+F('Rembrandt','warm shadow, light on hands and paper, heavy impasto')),
(30,98,"gabelleletter","A prisoner writing a desperate letter by a sliver of light in the cell of the Abbaye prison in Paris, stone walls, straw, a barred window"+", "+F('Georges de La Tour','a single candle, smooth face glowing out of black')),
(30,109,"loadstone",f"{DA} walking to and fro alone in the Temple gardens at night, deep in thought, a letter in his hand, the river and the lights of London beyond, "+F('Caspar David Friedrich','solitary figure, cold still moonlight, vast silence')),
(30,136,"twoletters",f"{DA} sitting up late at night writing two letters by a single candle at a small desk, his face grave and resolved, the house asleep, "+F('Georges de La Tour','a single candle flame, smooth faces glowing out of black')),
(30,141,"dover",f"A traveller in a dark cloak boarding the night packet boat at Dover in August 1792, the white cliffs pale in the moonlight, the dark sea toward France, "+F('J. M. W. Turner','luminous moonlit mist, dark sea, dissolving forms')),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, severed heads, corpses, hanging, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","").replace(" {J}-less","")} for e,c,s,p in S]
json.dump({"note":"Book II round 6: chapters XXI-XXIV (ep27-30), establishing shot first in each","tail":T,"slots":slots},open('/home/claude/cities/mj-b2r6.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b2r6-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Second · Round 6 · Chapters XXI–XXIV","hand":"%d scenes; every chapter opens on an establishing shot; the revolution painters take over"%len(slots),"pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[(p['n'],p['chars']) for p in out])
for s in slots:
  if '{' in s['prompt']: print('BRACE',s['slot'])

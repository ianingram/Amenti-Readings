import json
exec(open('/home/claude/cities/b2r1.py').read().split('S=[')[0])
PR="a tall wild red-faced Englishwoman of forty-five with a mass of fiery red hair under a tight odd bonnet, in a plain dark dress"
DF="a bull-necked grim Frenchman of forty with short black curly hair, in a red cap of liberty and a coarse waistcoat"
LL="a little golden-haired English girl of six"
N=", wide establishing view, figures small, "
F=lambda p,h: f"a finished oil painting in the manner of {p}, {h}"
S=[
# I In Secret (31)
(31,1,"road","A muddy French high road in the autumn of 1792, poplars stripped bare, a barrier of armed patriots in red caps stopping a lone horseman, a grey cold sky"+N+F('Georges Michel','dark brooding skies, sombre earth, heavy cloud')),
(31,5,"watchfulness",f"{DA} in a travelling cloak reining in his horse at a village barrier in France, patriots with muskets and tricolour cockades crowding round to read his papers by lantern-light, "+F('Louis-Leopold Boilly','crisp detailed figures, cool clear light, lively revolutionary street types')),
(31,30,"nightride",f"{DA} riding through the night on a French country road between two mounted patriots in red caps with muskets, a loose rope tied to his bridle, rain and darkness, "+F('Theodore Gericault','stormy night, powerful horses, dark rough paint')),
(31,49,"beauvais",f"An angry crowd in the yard of a posting-house at Beauvais surging toward {DA} as he dismounts, a blacksmith with a hammer shouting, a farrier pointing, torches, "+F('Honore Daumier','heavy ink-like shadows, rough expressive faces, massed crowd')),
(31,61,"paris","The walls and barrier of Paris at dawn in autumn 1792, heavily guarded gates, soldiers and patriots stopping carts and travellers, the city smoky beyond"+N+F('Pierre-Antoine Demachy','precise grey architecture, pale dawn light, small figures')),
(31,72,"guardroom",f"{DA} standing before a coarse officer at a table in a smoky guard-room at the gate of Paris, soldiers and patriots drinking and smoking, {DF} watching from the doorway, "+F('David Wilkie','small interior, warm smoky light, finely observed rough faces')),
(31,126,"walk",f"{DF} and {DA} walking side by side in silence through the streets of Paris in 1792, armed patriots at every corner, a crowd gathered round a man reading a decree, "+F('Louis-Leopold Boilly','crisp detailed figures, cool clear light, revolutionary street life')),
(31,152,"laforce","The dark gate and walls of La Force prison in Paris on an autumn evening, a guard with a lantern, the heavy wicket door open"+N+F('Hubert Robert','gloomy stone architecture, low evening light, small figures')),
(31,155,"ghosts",f"A long vaulted prison room in La Force filled with imprisoned French aristocrats in faded silks and powder, standing and sitting with ghostly courtly grace in the gloom, {DA} entering at the door, "+F('Hubert Robert','pale ghostly light, faded elegance, dim vaulted stone')),
(31,175,"cell",f"{DA} alone in a small bare prison cell with a chair, a table and a straw mattress, pacing, a single high barred window, dusk light, "+F('Jacques-Louis David','cold severe light, bare stone, a single sculptural figure')),
# II The Grindstone (32)
(32,1,"stgermain","The Saint Germain quarter of Paris in September 1792, a grand old hotel with a courtyard behind high gates, the street empty and shuttered, a red sky of rumour"+N+F('Hubert Robert','golden hazy light, grand silent architecture, tiny figures')),
(32,7,"lorrynight",f"{LO} alone at night in a grand abandoned room of a Paris hotel turned bank office, a single candle, gilded panelling, a window onto a dark courtyard, "+F('Jean-Baptiste-Simeon Chardin','soft candle glow, grainy quiet surface, still solitude')),
(32,15,"arrival",f"{LU} and {MA} bursting into a candle-lit room in a Paris hotel at night, Lucie pale with terror, {LO} rising from his desk in astonishment, "+F('Jean-Baptiste Greuze','dramatic tender gestures, pearly flesh, warm shadows')),
(32,46,"courtyard","A crowd of wild men and women pouring into a moonlit Paris courtyard at night in September 1792, torches flaring, a great grindstone in the middle, seen from a high window"+N+F('Francisco Goya','dark scraped blacks, red torchlight, frantic rough brushwork')),
(32,48,"grindstone","Two wild men turning a great double-handled grindstone in a Paris courtyard at night by torchlight, sparks flying, a dark crowd crowding round with weapons to be sharpened, seen from far above, faces lost in shadow, "+F('Francisco Goya','dark scraped blacks, red torchlight, nightmarish rough brushwork')),
(32,54,"doctorcrowd",f"{MA} with streaming white hair standing among a torch-lit crowd in a Paris courtyard at night, raising his hands and speaking, the crowd lifting him on their shoulders and shouting, "+F('Eugene Delacroix','turbulent brushwork, red torchlight, surging crowd')),
(32,58,"stupor",f"{LU} collapsed on the floor clinging to the hand of {LO}, {PR} kneeling over a sleeping child on a sofa, a dim room at night, red glow at the curtained window, "+F('Rembrandt','deep warm shadow, red window glow, heavy impasto')),
(32,65,"dawn","Grey dawn over a Paris courtyard after a night of terror, the great grindstone standing alone and abandoned, mist rising, empty cobbles"+N+F('Caspar David Friedrich','cold pale dawn light, stillness, desolation')),
# III The Shadow (33)
(33,1,"rueview","A quiet old Paris street in 1792 with tall shuttered houses, a lodging near the bank, a few anxious passers-by, a grey morning"+N+F('Louis-Leopold Boilly','crisp clear grey light, precise houses, small figures')),
(33,6,"lodging",f"{LU} with {LL} and {PR} being settled into a bare Paris lodging by {LO}, trunks on the floor, a window onto a grey street, "+F('Martin Drolling','calm clear interior light, careful detail, quiet domestic scene')),
(33,36,"visit",f"{DF} and a stout dark Frenchwoman knitting, with a fierce short woman behind them, climbing a dark Paris staircase led by {LO}, menacing shadows on the wall, "+F('Joseph Wright of Derby','single lamp light, long shadows, glowing faces')),
(33,81,"shadow",f"{LU} kneeling and clasping her child {LL} before a stout dark Frenchwoman who stands knitting and looking down at them coldly, a dim Paris room, her shadow falling across them, "+F('Jacques-Louis David','cold hard light, severe sculptural figures, long dark shadow')),
# IV Calm in Storm (34)
(34,1,"terror","Paris in the Terror of 1793 seen from the river at evening, towers of Notre Dame against a lurid sky, a dark crowd in the far square, smoke rising"+N+F('Hubert Robert','golden smoky light, vast architecture, small figures')),
(34,8,"doctorchanged",f"{MA} standing tall and calm in a Paris room, his white hair streaming, a kindled resolute look in his eyes, {LO} gazing at him in wonder, strong window light, "+F('Jacques-Louis David','cold heroic clarity, sculptural figures, severe light')),
(34,12,"inspector",f"{MA} walking through a crowded Paris prison yard as inspecting physician, prisoners and gaolers making way for him, his bag in hand, grey light, "+F('Louis-Leopold Boilly','crisp detailed figures, cool clear light, crowded scene')),
(34,17,"noquarter","A Paris square in 1793 under a grey sky, carts of prisoners rumbling across the cobbles toward a distant scaffold, a silent crowd watching, the scaffold small on the horizon"+N+F('Pierre-Antoine Demachy','precise grey architecture, sombre light, tiny figures, no close detail')),
(34,20,"guillotine","The Place de la Revolution in Paris in 1793 seen from far away, a dark tall scaffold rising over a vast silent crowd, grey sky, the city and river beyond"+N+F('Pierre-Antoine Demachy','precise grey architecture, distant cold view, tiny figures')),
(34,21,"steadyhead",f"{MA} walking with a steady head through a torch-lit Paris street among the terrors of 1793, a crowd parting before him, banners and red caps, "+F('Theodore Gericault','dark dramatic shadows, rough vigorous paint, strong figures')),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, severed heads, corpses, executions, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","")} for e,c,s,p in S]
json.dump({"note":"Book III round 1: chapters I-IV (ep31-34)","tail":T,"slots":slots},open('/home/claude/cities/mj-b3r1.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b3r1-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Third · Round 1 · Chapters I–IV","hand":"%d scenes; each chapter opens on an establishing shot; violence kept far off"%len(slots),"pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[(p['n'],p['chars']) for p in out])

import json
LO="a neat elderly English banker of sixty in a brown suit and a sleek close flaxen wig, clean-shaven"
DM="a dignified upright old physician with thick snow-white hair, clean-shaven, in a black coat"
PR="a tall wild red-faced Englishwoman of forty with a mass of fiery red hair under a tight odd bonnet, in a plain dark dress"
LU="a slight pretty young Englishwoman with long golden curls, in a pale summer dress"
CA="a careworn barrister of forty with a long lean face, dark eyes and untidy dark hair, clean-shaven, in a dark travelling coat"
BA="a sly handsome Englishman of fifty in a rough revolutionary carmagnole jacket and red cap, with a hooked nose"
JC="a rough London porter of forty with stiff spiky black hair standing up like iron spikes, small close-set eyes and an unshaven jaw, in a worn brown coat"
MD="a stout dark Frenchwoman of forty with a steady cold face"
YM="a young dark-eyed French doctor of thirty in a black coat and powdered hair"
N=", wide establishing view, figures small, "
F=lambda p,h: f"a finished oil painting in the manner of {p}, {h}"
S=[
(25,49,None,"meditating",f"{DM} sitting deep in thought in an armchair by a sunlit window in a quiet London drawing room in 1781, chin on his hand, and {LO} waiting patiently beside him without a word, "+F("Jean-Baptiste-Simeon Chardin","quiet morning light, still figures, soft warm palette")),
(25,85,None,"hands",f"{LO} and {DM} clasping hands across a small breakfast table in a sunny London room in 1781, two old friends with grave kind faces, "+F("Thomas Gainsborough","soft feathery brushwork, warm summer light")),
(25,100,None,"shaded",f"{DM} sitting with his forehead shaded by his hand, deeply troubled, and {LO} watching him anxiously, a London room in 1781, a small shoemaker bench just visible in a dim corner, "+F("David Wilkie","intimate genre scene, warm shadow")),
(25,123,"the day in the country","country","Two elderly English gentlemen, one in a brown suit and flaxen wig, the other with snow-white hair in a black coat, walking slowly along a sunny country lane between hedgerows and meadows outside London in 1781"+N+F("John Constable","fresh greens, luminous summer clouds")),
(12,76,None,"drawingroom",f"{LO} and {PR} sitting together in friendly talk in a quiet sunny drawing room in Soho in 1780, plain pretty furniture, flowers in a jug, "+F("Johannes Vermeer","window light, calm interior")),
(12,114,None,"walking",f"at night {DM} walking slowly up and down a dim bedroom arm in arm with {LU}, her head against his shoulder, in 1780, "+F("Georges de La Tour","a single candle, deep shadow, tender and quiet")),
(12,116,None,"echoes","A quiet street corner near Soho Square in London on a fine Sunday afternoon in 1780, old brick houses, a plane tree, long shadows, distant figures approaching along the empty street"+N+F("Canaletto","clear light, precise architecture")),
(18,3,None,"stryver","a stout red-faced barrister with heavy jowls in a powdered wig and black gown with white bands, lounging smugly in his cluttered chambers in the Temple in London in 1781, feet up, law books and papers, "+F("William Hogarth","satirical, warm interior light")),
(38,143,None,"brandy",f"{CA} pouring a glass of brandy at a candle-lit table in a Paris room at night in 1793, calm and cold, a nervous spy in a red cap watching him across the table, "+F("Gerrit van Honthorst","candlelight on faces, deep darkness")),
(38,145,"that terrible woman","fear",f"{MD}, a red cap on her black hair, knitting steadily behind the counter of a dark Paris wine-shop and looking up ominously at {BA} who talks to her, 1793, "+F("Francisco Goya","dark ominous browns, menace")),
(38,162,None,"faltering",f"close view: {BA} losing his composure, sweat on his brow, his smooth smile faltering, candlelight in a Paris room at night in 1793, "+F("Jean-Baptiste Greuze","expressive face, warm candlelight")),
(38,188,None,"goblin",f"{JC} with his hair standing on end, his huge spiky goblin-like shadow thrown on the wall by a candle behind two gentlemen and a spy at a table in a Paris room at night in 1793, comic and eerie, "+F("Joseph Wright of Derby","candlelight, enormous shadow on the wall")),
(21,83,None,"fountain","Peasant men and women whispering together at a stone village fountain in France at dusk in 1780, glancing up fearfully toward a grim prison on a crag above the village"+N+F("Jules Breton","dusk light, bowed figures, earth colours")),
(21,93,None,"gallows","At grey dawn beside a stone village fountain in France in 1780, soldiers and workmen raising a tall bare timber gallows forty feet high, the village still asleep, no one hanging"+N+F("Francisco Goya","grey dawn, dark menace")),
(21,99,"When I left the village","shadow","A lone French peasant in a blue cap on a hilltop at sunset looking back at a village far below, the long black shadow of a tall bare gallows stretching across the roofs and the church, no one hanging"+N+F("Caspar David Friedrich","red sunset, long shadows, solitude")),
(21,127,None,"register",f"close view: the strong hands of {MD} knitting by candlelight at a wine-shop counter in Paris in 1780, the rows of stitches like a secret code, "+F("Jean-Baptiste-Simeon Chardin","quiet still life light, warm shadow")),
(40,56,None,"barred","a poor French peasant family in 1757 eating a little meat in fear in a dark cottage, the door barred and the shutters closed, gaunt watchful faces, "+F("Louis Le Nain","earthy browns, solemn stillness")),
(40,59,None,"pride",f"in a dark loft over a stable by lantern light in 1757 a haughty French nobleman in a rich coat looking down coldly at a dying peasant boy of seventeen lying on hay with defiant eyes, {YM} kneeling between them, no blood, "+F("Caravaggio","hard light, deep black shadow")),
(40,62,"I saw her pass me on the road","road","A nobleman's grand carriage passing along a poplar-lined country road in France in 1757, a young peasant woman's pale face at its window, a young peasant man standing helpless by the roadside"+N+F("Claude-Joseph Vernet","grey overcast light, long road")),
(40,65,None,"swords","still life by lantern light: the broken pieces of a gentleman's sword and an old soldier's sword lying among trampled hay and straw on the floor of a stable loft in 1757, "+F("Francisco de Zurbaran","stark still life, deep darkness")),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, wounds, nudity, severed heads, corpses, hanging body, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"at":a,"prompt":p.replace("'","")} for e,c,a,s,p in S]
json.dump({"note":"Long holds round 1: ch12, 18, 21, 25, 38, 40","tail":T,"slots":slots},open('mj-holds1.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
groups=[[s for s in slots if s['ep'] in (25,12,18)],[s for s in slots if s['ep']==38],[s for s in slots if s['ep'] in (21,40)]]
pastes=[]
for g in groups:
    cur=[]
    for s in g:
        if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
        cur.append(s)
    pastes.append(cur)
out=[{"id":"holds1-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Books II–III · the longest holds (chapters XII, XVIII, XXI, XXV, XXXVIII, XL)","hand":"20 scenes, each splitting a picture that now holds 7–13 minutes","pastes":out}]
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print([(p['n'],p['chars'],p['label'][:60]) for p in out])

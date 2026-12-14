import json
exec(open('/home/claude/cities/b2r1.py').read().split('S=[')[0])
CA="a careworn man of forty with a long lean face, dark eyes and untidy dark hair, clean-shaven"
DA="a handsome gentleman of thirty with a long lean face, high cheekbones, straight dark brows and dark hair, pale from prison"
LU="a slight pretty young Englishwoman with long golden curls, in a plain dark dress"
PR="a tall wild red-faced Englishwoman of forty-five with a mass of fiery red hair under a tight odd bonnet, in a plain dark dress"
MD="a stout dark Frenchwoman of forty-five with a steady cold face and black hair under a red cap, a rough robe"
SM="a slight pale French seamstress of twenty, gentle and frightened, with large patient eyes, in a plain grey dress"
LL="a little golden-haired English girl of seven"
N=", wide establishing view, figures small, "
F=lambda p,h: f"a finished oil painting in the manner of {p}, {h}"
S=[
# XIII Fifty-two (43)
(43,1,"conciergeriedawn","The black prison of the Conciergerie on the Seine on a dark winter morning in 1793, its towers lost in fog, the river grey and still"+N+F('Georges Michel','dark brooding sky, fog, sombre tones')),
(43,3,"doomed","A dark vaulted prison hall in the Conciergerie crowded with the fifty-two condemned of the day, an old farmer-general, a young seamstress, nobles and peasants together, grey winter light from a high window, "+F('Hubert Robert','pale ghostly light, vaulted stone, solemn crowd')),
(43,9,"letter",f"{DA} alone in a bare prison cell writing a long last letter by a single candle, his face calm and grave, "+F('Georges de La Tour','a single candle, smooth face glowing out of black')),
(43,13,"dream",f"A dream vision of a happy family in a sunny English garden, {LU} and {LL} under a plane-tree, a young man coming home to them, soft golden light, "+F('Thomas Gainsborough','feathery brushwork, golden dreamy light, soft greens')),
(43,20,"pacing",f"{DA} walking to and fro in his cell with his arms folded on his breast, the clocks striking, a grey square of window light on the floor, "+F('Jacques-Louis David','cold severe light, bare stone, single sculptural figure')),
(43,43,"cartonarrives",f"{CA} entering a bare prison cell and putting a finger to his lips, {DA} springing up in astonishment, a gaoler closing the door behind, "+F('Rembrandt','deep warm shadow, one shaft of light, heavy impasto')),
(43,85,"exchange",f"Two men who look alike in a dim prison cell, {CA} holding a small cloth to the face of {DA}, who slumps senseless into a chair, a coat being exchanged, "+F('Georges de La Tour','single candle, smooth faces glowing out of black, hushed tension')),
(43,127,"darkroom",f"{CA} standing by the wall in a dim corner of a large dark prison room among the condemned, a slight pale young seamstress coming up to him, dark winter light, "+F('Pierre-Paul Prudhon','soft shadowy modelling, dim light, tender melancholy')),
(43,128,"seamstress",f"{SM} looking up at {CA} with patient frightened eyes in a dark prison room, taking his hand, other condemned prisoners in shadow behind, "+F('Pierre-Paul Prudhon','soft shadowy modelling, dim cold light, tender melancholy')),
(43,166,"coach",f"A travelling coach stopped at the barrier of Paris in the winter afternoon, {LO} showing papers to a guard, a pale unconscious man slumped inside beside {LU} and her child, {MA} staring blankly, "+F('Joseph Wright of Derby','low winter light, tense faces, deep shadow')),
(43,177,"road","A travelling coach racing along a bare French country road at dusk in winter, ruinous buildings, tanneries and solitary farms flying past, an avenue of leafless trees"+N+F('Georges Michel','dark brooding sky, bare trees, sombre earth')),
# XIV The Knitting Done (44)
(44,1,"saintantoinedark","Saint Antoine on a dark winter morning in 1793, the narrow street empty, the shutters of the wine-shop closed, a drum leaning at a door"+N+F('Atkinson Grimshaw','cold blues, wet stone, faint amber light')),
(44,3,"council",f"{MD} holding a dark council in a corner of a Paris wine-shop with the Vengeance and a grim juryman, leaning in close, cold and determined, a single window, "+F('Honore Daumier','heavy ink-like shadows, sombre browns, menacing faces')),
(44,85,"madamewalks",f"{MD} walking with a firm stride through the Paris streets, a loaded pistol in her bosom and a sharpened dagger at her waist, her rough robe swinging, people stepping aside, "+F('Jacques-Louis David','cold hard light, severe sculptural figure, relentless')),
(44,89,"jerrygoes",f"{J} and {PR} in a bare Paris lodging, Miss Pross urgently sending him off with a message, a packed bag, cold light through the window, "+F('David Wilkie','clear interior light, expressive faces, small room')),
(44,155,"alone",f"{PR} alone in deserted Paris rooms bathing her red swollen eyes at a basin, half-imagined faces in the shadows behind her, "+F('Godfried Schalcken','candle and dim light, smooth glazes, dark surroundings')),
(44,160,"confrontation",f"{MD} and {PR} facing each other across a bare Paris room, the Frenchwoman cold and scornful, the Englishwoman with her back to the door and her arms spread, each speaking her own language, "+F('Jacques-Louis David','cold hard light, two powerful figures, dramatic tension')),
(44,210,"struggle",f"{PR} seizing {MD} round the waist in a fierce struggle in a bare Paris room, holding her with all her strength, a flash of smoke, no blood, "+F('Theodore Gericault','violent straining bodies, dark dramatic shadows, rough vigorous paint')),
(44,219,"keyriver",f"{PR} in a veiled bonnet crossing a Paris bridge and dropping a door key into the river, Notre Dame looming in the grey afternoon, "+F('J. M. W. Turner','misty grey light, dissolving river, vague cathedral')),
(44,251,"deaf",f"{PR} and {J} driving away in a small carriage through the Paris barrier in the afternoon, she staring ahead, he looking anxiously at her, "+F('Louis-Leopold Boilly','crisp clear light, precise street, lively small figures')),
# XV The Footsteps Die Out For Ever (45)
(45,1,"tumbrils","Six tumbrils rumbling through the narrow streets of Paris on a winter afternoon in 1793, crowds lining the way, the condemned standing in the carts, a guard of horsemen"+N+F('Pierre-Antoine Demachy','precise grey architecture, sombre winter light, small figures')),
(45,9,"furrow","The long crooked furrow of the death-carts ploughing through the crowds of the rue Saint-Honore, faces at every window, women knitting on chairs"+N+F('Louis-Leopold Boilly','crisp detailed figures, cool grey light, crowded street')),
(45,11,"cartontumbril",f"{CA} standing in a tumbril with his hands tied, calm and composed, the slight pale seamstress holding his hand beside him, faces of the crowd turned up to them, "+F('Paul Delaroche','theatrical stillness, polished detail, grave dramatic light')),
(45,29,"knitters","A row of women sitting on chairs knitting beside the scaffold in the Place de la Revolution, one chair empty, the Vengeance calling out, the great crowd behind"+N+F('Honore Daumier','heavy ink-like shadows, massed crowd, ominous grey light')),
(45,46,"together",f"{CA} lifting {SM} down from the tumbril and holding her hand, both looking into each others eyes with calm courage, the crowd blurred behind, "+F('Pierre-Paul Prudhon','soft shadowy modelling, pale winter light, tender melancholy')),
(45,58,"kindface",f"Close view of {SM} gazing up into the kind strong face of {CA}, her fear gone, a pale winter light on them both, "+F('Pierre-Paul Prudhon','soft shadowy modelling, luminous pale light, tender stillness')),
(45,71,"vision","A prophetic vision of a beautiful new Paris rising from the abyss, a bright city under a clear sky, people walking free in sunlit streets, a river glittering"+N+F('Claude Lorrain','golden luminous light, serene ideal city, distant hazy figures')),
(45,72,"england",f"A peaceful English home in later years, {LU} grown older with silver in her golden hair, a family gathered round, {MA} old and serene, a sunny garden, "+F('Thomas Gainsborough','feathery brushwork, golden afternoon light, soft greens')),
(45,74,"son","A distinguished young lawyer bringing his golden-haired little son to a quiet place by the river in Paris, years later, telling him a story, the city at peace, soft evening light"+N+F('Jean-Baptiste-Camille Corot','silvery soft light, feathery trees, calm river')),
(45,75,"farbetter","A single figure seen from behind against a vast luminous sky at sunset over the rooftops of Paris, an immense calm light breaking through the clouds, peace"+N+F('J. M. W. Turner','radiant dissolving golden light, vast sky, sublime calm')),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, guillotine blade, severed heads, corpses, executions, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","")} for e,c,s,p in S]
json.dump({"note":"Book III round 4: chapters XIII-XV (ep43-45), the end","tail":T,"slots":slots},open('/home/claude/cities/mj-b3r4.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b3r4-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Third · Round 4 · Chapters XIII–XV · the end","hand":"%d scenes; establishing shots lead; the scaffold never shown close"%len(slots),"pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[(p['n'],p['chars']) for p in out])

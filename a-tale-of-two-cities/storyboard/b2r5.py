import json
exec(open('/home/claude/cities/b2r1.py').read().split('S=[')[0])
PR="a tall wild red-faced Englishwoman of forty with a mass of fiery red hair under a tight odd bonnet, in a plain dark dress"
F=lambda p,h: f"a finished oil painting in the manner of {p}, {h}"
S=[
# redo of the two Chapter XIV prints: oil crowds before giant prints
(20,23,"printwall1",f"A crowd of Londoners in 1781 gathered in a narrow street before an enormous hand-coloured satirical print fifteen feet high pasted on a brick wall, the print showing a jeering mob round a hearse, people pointing and laughing, {F('George Morland','earthy browns, rough loose handling, overcast English light')}"),
(20,49,"printwall2",f"A great crowd in a London street in 1781 gazing up at a giant caricature print twenty feet wide hung across a shopfront, the print showing a rowdy mob riding a funeral coach, apprentices on shoulders, a lamplighter on his ladder, {F('Francis Wheatley','fresh clear colour, airy street light, lively delicate figures')}"),
# XVII One Night
(23,3,"glory",f"A glorious sunset over a quiet street corner in Soho in 1781, {MA} and {LU} sitting together under a plane-tree in a little yard, golden light through the leaves, {F('Thomas Gainsborough','feathery brushwork, golden evening light, soft green shadows')}"),
(23,8,"happy",f"{LU} sitting at the feet of her father {MA} under a tree at dusk, her hand in his, both looking at the rising moon, tender and quiet, {F('George Romney','loose silvery brushwork, pale twilight, simple broad masses')}"),
(23,26,"prisonmoon",f"An old prisoner at the barred window of a stone cell looking up at the moon, pale moonlight falling across the floor, a lonely vision of a girl faint in the moonbeams, {F('Caspar David Friedrich','still cold moonlight, solitary figure seen from behind, vast silence')}"),
(23,51,"asleep",f"{MA} asleep in bed by moonlight, his white hair spread on the pillow, {LU} bending over him with a candle and laying her hand on his breast, {F('Joseph Wright of Derby','a single candle against deep shadow, glowing faces')}"),
# XVIII Nine Days
(24,3,"weddingday",f"A bright wedding morning in a London house in 1781, {LU} in a simple white gown with {PR} fussing over her veil and {LO} in his best brown coat smiling, sunlight through tall windows, {F('Johann Zoffany','crisp detail, bright morning light, polished conversation-piece finish')}"),
(24,42,"pale",f"{MA} coming out of his study deadly pale beside {DA}, the wedding party waiting in the hall, {LU} turning to him in concern, {F('Jean-Baptiste Greuze','pearly flesh tones, anxious tender gestures, warm grey shadows')}"),
(24,44,"church",f"A small quiet wedding in an old London church in 1781, {DA} and {LU} before the altar, {MA}, {LO} and {PR} standing by, light streaming through clear windows, {F('William Powell Frith','crowded detail, clear daylight, many observed faces')}"),
(24,48,"carriage",f"{LU} in her wedding dress leaning from a carriage window to kiss her father {MA} goodbye in a quiet Soho street, the carriage about to drive off, {F('Francis Wheatley','fresh clear colour, airy street light, delicate figures')}"),
(24,72,"relapse",f"{MA} bent over a shoemakers bench in a dim corner of his room, busily working at a shoe, white hair falling forward, {LO} standing horrified at the door, {F('Rembrandt','deep warm shadow, one shaft of light, heavy impasto')}"),
(24,94,"vigil",f"{LO} keeping watch late at night in a chair by a dying fire while an old man works at a shoemakers bench in the shadows, nine days of worry on his face, {F('Georges de La Tour','a single candle, smooth faces glowing out of black')}"),
# XIX An Opinion
(25,4,"morning",f"Early morning sunlight streaming into a London study, {MA} in his dressing-gown reading quietly by the window as if nothing had happened, {LO} waking stiffly in a chair, {F('Johannes Vermeer','pure morning light from a side window, calm stillness, pearly colour')}"),
(25,24,"opinion",f"{LO} and {MA} talking seriously at a breakfast table in a sunny London room, the banker leaning forward with a careful question, the doctor thoughtful, {F('Arthur Devis','neat small figures, clear even light, tidy Georgian interior')}"),
(25,124,"chopper",f"{LO} at night by candlelight chopping a shoemakers bench to pieces with a chopper in a dim room, {PR} holding the candle, both looking guilty as conspirators, {F('Joseph Wright of Derby','one candle flame, deep shadows, glowing faces')}"),
(25,124,"burning",f"{PR} and {LO} burning the broken pieces of a shoemakers bench in a kitchen fire at night and burying tools and leather in the garden by lantern, {F('Godfried Schalcken','candle and fire glow, smooth glazes, dark surroundings')}"),
# XX A Plea
(26,3,"carton",f"{CA} arriving at a London house to congratulate a newly married pair, standing awkwardly in the doorway with his hat in hand, {DA} welcoming him, afternoon light, {F('Henry Raeburn','bold square brushstrokes, strong side light')}"),
(26,35,"plea",f"{CA} and {DA} standing together at a window in a London drawing room, Carton speaking earnestly with his hand on the sill, his face strange and sad, {F('Henry Raeburn','bold square brushstrokes, strong side light, plain background')}"),
(26,66,"goldenhead",f"Night in a London bedroom, {DA} bending over {LU} and folding her in his arms, a single lamp, and through the window a lonely figure pacing the dark street below, {F('Joseph Wright of Derby','lamp-glow against night, tender faces, deep blue shadows')}"),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","")} for e,c,s,p in S]
json.dump({"note":"Book II round 5: print-wall redo (ch XIV) + chapters XVII-XX (ep23-26)","tail":T,"slots":slots},open('/home/claude/cities/mj-b2r5.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b2r5-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Second · Round 5 · the print walls + Chapters XVII–XX","hand":"%d scenes; each paste opens with one white canvas"%len(slots),"pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[(p['n'],p['chars']) for p in out])

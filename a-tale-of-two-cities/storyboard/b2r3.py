import json
exec(open('/home/claude/cities/b2r1.py').read().split('S=[')[0])
exec(open('/home/claude/cities/b2r2.py').read().split('S=[')[0].split("exec(")[0])
PR="a tall wild red-faced Englishwoman of forty with a mass of fiery red hair under a tight odd bonnet, in a plain dark dress"
MQ="a haughty French marquis of sixty, handsomely dressed in pale silk and lace, with a face like a fine pale mask, thin pinched nostrils and straight dark brows"
RM="a small sinewy French road-mender in a blue cap and rags"
S=[
(15,3,"courtyard",f"A heavy mass of stone chateau at night with a large stone courtyard and two stone sweeps of stair meeting at a terrace, stone urns, stone flowers, stone lions and carved stone human faces everywhere, a single torch, {OB}Giovanni Battista Piranesi"),
(15,4,"steps",f"{MQ} climbing a broad flight of shallow stone steps at night behind a servant carrying a flaming torch, the darkness disturbed, an owl in the stable roof, {OB}Joseph Wright of Derby"),
(15,5,"hall",f"A grim stone hall of a French chateau hung with old boar-spears, swords and hunting knives, riding whips on the wall, a torch throwing long shadows, {O}Hubert Robert"),
(15,7,"supper",f"A round tower room in a French chateau laid for supper for two, a small lofty room with its window open to the night, the blind slats against the blackness, gilt chairs and candles, {O}Jean-Baptiste-Simeon Chardin"),
(15,83,"nephew",f"{DA} and {MQ} facing each other across a candle-lit supper table in a round tower room of a chateau, the uncle smiling coldly, the nephew grave and earnest, {OB}Jacques-Louis David"),
(15,124,"uncle",f"Close view of {MQ} standing very still by a candle, every fine line of his white face cruelly and craftily compressed, a cold smile, deep shadow, {OB}Jacques-Louis David"),
(15,174,"bedroom",f"{MQ} in a loose chamber-robe pacing his rich bedroom in a French chateau on a hot still night, a great curtained bed, candlelight, tapestries, {O}Jean-Honore Fragonard"),
(15,181,"stonefaces",f"Carved stone faces of lions and men on the walls of a dark chateau staring blindly into the black night, dead darkness over the landscape, {OB}Giovanni Battista Piranesi"),
(15,183,"dawn",f"Dawn over a French chateau and its village, the sun touching the tops of still trees and pouring over the hill, the chateau fountain glowing, the stone faces reddening, {O}Claude Lorrain"),
(15,186,"bell",f"Morning at a French chateau, servants running across the stone courtyard in alarm, the great bell of the chateau ringing in its tower, horses saddled in haste, {OB}Hubert Robert"),
(15,188,"villagers",f"All the poor people of a French village standing about their little fountain in the morning whispering low, {RM} among them, a great chateau on the hill above, {O}Jean-Francois Millet"),
(16,3,"teacher",f"{DA} teaching French literature to a young English scholar at a table in a sunny Cambridge study in 1781, books, an open window onto a college quad, {O}Arthur Devis"),
(16,9,"armchair",f"{MA} reading in his armchair by a window in a quiet London room on a summer evening, healthy and composed, books around him, golden light, {O}Johannes Vermeer"),
(16,55,"confession",f"{DA} sitting before {MA} in a quiet study and speaking earnestly of his love, the doctor turning his face away and raising his hand, summer evening light, {O}Jean-Baptiste Greuze"),
(16,66,"armsofchair",f"{MA} resting his hands on the arms of his chair and looking down at the floor, troubled, a young man waiting before him, dim evening light in a London study, {OB}Rembrandt"),
(16,94,"promise",f"{MA} taking the hand of {DA} and giving him his promise, both standing, grave and moved, warm lamplight in a London study, {O}Joshua Reynolds"),
(16,118,"hammer",f"Lucie with long golden curls coming home at night to a dark London house and hearing a low hammering sound from her fathers bedroom, standing frightened at the door with a candle, {OB}Joseph Wright of Derby"),
(17,6,"doubletides",f"{CA} at dawn after a long night of work, hollow-eyed, wet towels at his feet, piles of papers, candles burnt down, grey window light, {OB}Henry Fuseli"),
(17,39,"stryverhome",f"{ST} standing with his back to a blazing fire in his lawyers chambers lecturing {CA} who slouches in an armchair with a glass of punch, {O}William Hogarth"),
(17,68,"doll",f"{CA} drinking a bumper of punch and looking at {ST} over the rim of the glass with a sardonic face, firelight, bottles, the night late, {O}Thomas Rowlandson"),
(17,84,"marry",f"{ST} pointing a heavy finger at {CA} across the punch table, advising him to marry and provide for himself, Carton staring into the fire, {O}William Hogarth"),
(18,6,"shouldering",f"{ST} shouldering his way along Fleet Street in 1781 in fine summer weather, swinging his cane, the crowd squeezed against the walls by his bulk, Temple Bar ahead, {O}Thomas Rowlandson"),
(18,11,"toobig",f"{ST} bursting into the cramped dark back room of an old London bank, much too big for the space, old clerks in distant corners looking at him as if squeezed against the wall, {LO} rising from his desk, {O}William Hogarth"),
(18,97,"advice",f"{LO} at his desk in a dark old bank leaning forward and quietly advising {ST}, who sits back astonished with his hands on his knees, {O}Johann Zoffany"),
(18,112,"burstout",f"{ST} bursting out of the door of an old London bank in a temper, the air rushing after him, two ancient clerks bowing behind the counter, Fleet Street beyond, {O}Thomas Rowlandson"),
(18,121,"books",f"{ST} at night among a mass of books and papers spread over his chambers, pretending to be busy, {LO} at the door with his hat in hand, candlelight, {O}William Hogarth"),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","")} for e,c,s,p in S]
json.dump({"note":"Book II round 3: chapters IX-XII (ep15-18)","tail":T,"slots":slots},open('/home/claude/cities/mj-b2r3.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b2r3-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Second · Round 3 · Chapters IX–XII","hand":"%d scenes; each paste opens with one white canvas"%len(slots),"pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[(p['n'],p['chars']) for p in out])

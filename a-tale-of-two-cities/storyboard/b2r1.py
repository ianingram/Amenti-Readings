import json
J="a rough London porter of forty with stiff spiky black hair standing up like iron spikes, small close-set eyes and an unshaven jaw, in a worn brown coat"
YJ="his sharp-faced boy of twelve with the same spiky black hair"
MC="a meek tidy woman in a plain grey gown and white cap"
DA="a handsome young gentleman of twenty-five with a long lean face, high cheekbones, straight dark brows, dark eyes and dark hair neatly tied back, clean-shaven, in a dark coat and white cravat"
CA="a young barrister of twenty-five with a long lean face, dark eyes and untidy dark hair falling loose, clean-shaven, in a loose black gown and loosened cravat"
ST="a stout red-faced barrister with heavy jowls in a powdered wig and black gown with white bands"
LU="a slight pretty young Englishwoman of twenty-two with long golden curls, in a pale blue silk gown"
MA="a dignified upright old physician with thick snow-white hair, clean-shaven, in a black coat"
LO="a neat elderly English banker of sixty in a brown suit and a sleek close flaxen wig, clean-shaven"
JU="an old English judge in scarlet robes and a full-bottomed white wig"
O="a finished oil painting on canvas with visible brushstrokes, in the manner of "
OB="a finished oil painting on canvas with bold visible brushstrokes, in the manner of "
S=[
# ep, cue, slot, prompt
(7,4,"tellsons",f"Tellsons Bank beside the stone arch of Temple Bar in London in 1780, a small dark ugly old-fashioned bank front squeezed between timber houses, Fleet Street busy with carriages, hackney coaches and walkers under a grey sky, wide street view, {O}Canaletto"),
(7,10,"hutches",f"Inside a cramped dark old London bank in 1780, the oldest of clerks in powdered wigs bent over great ledgers in dim wooden cupboards and hutches, dusty light from one small barred window, a low angle across the counters, {O}Jean-Baptiste-Simeon Chardin"),
(7,12,"alley",f"Hanging-sword-alley in Whitefriars London on a windy March morning in 1780, a narrow grimy lane of crooked timber houses, washing flapping, a single lamp, grey dawn light, looking down the alley, {O}Thomas Rowlandson"),
(7,20,"boot",f"A poor two-room London lodging at dawn, {J} sitting up in bed under a patchwork counterpane throwing a muddy boot across the room at {MC} who kneels praying in a corner, {YJ} watching in his shirt, comic and grim, {O}William Hogarth"),
(7,52,"breakfast",f"A bare London lodging at breakfast, {J} red-eyed and grim worrying his bread at a small deal table, {MC} with folded hands saying grace, {YJ} grinning, morning light through a single dirty pane, {O}William Hogarth"),
(7,55,"stool",f"Early morning on Fleet Street in 1780, {J} walking to work in a battered three-cornered hat, {YJ} trotting beside him carrying a wooden stool cut down from a broken chair, smoke and chimneys, crowds of clerks, {O}Thomas Rowlandson"),
(7,56,"encamped",f"{J} sitting on a low wooden stool with straw at his feet outside the door of a dark old bank by the stone arch of Temple Bar, touching his three-cornered hat to elderly bankers passing in, {YJ} beside him, carriages and mud of Fleet Street, {O}Paul Sandby"),
(7,58,"porter",f"A clerk in a wig putting his head out of a dark bank doorway calling for a porter, {J} springing up from his stool, Temple Bar arch behind, bustle of Fleet Street, a lively street moment, {O}Thomas Rowlandson"),
(7,61,"rust",f"Close view of {YJ} sitting alone on a wooden stool in the straw outside a London bank, frowning and puzzled, watching his father walk off down the street, dim morning light, Temple Bar arch behind, {O}Francis Wheatley"),
(8,12,"clerk",f"Inside a dim old London bank, the oldest of clerks with surprised spectacles folding and sealing a note at a high desk, {J} standing before him holding his three-cornered hat, candlelight on dark wood, {O}Jean-Baptiste-Simeon Chardin"),
(8,44,"newgate",f"The street outside Newgate Prison and the Old Bailey courthouse in London in 1780, grim massive stone walls, a tainted jostling crowd pushing toward the court, low grey sky, wide street view, {OB}Gustave Dore"),
(8,48,"squeeze",f"{J} squeezing himself through a narrow grudging door into a packed London courtroom in 1780, a doorkeeper scowling, a crush of spectators beyond, warm stale light, {O}Thomas Rowlandson"),
(8,63,"court",f"The packed Old Bailey courtroom in 1780 seen from the public gallery, wigged barristers at a green-covered table, {LO} sitting among them, crowded benches of staring spectators, tall windows, daylight and dust, wide view, {O}Thomas Rowlandson and Augustus Pugin"),
(8,71,"judge",f"{JU} entering the high bench of a crowded London courtroom, everyone rising and settling, scarlet against dark oak panelling, a stir in the crowd, low angle, {OB}John Singleton Copley"),
(8,73,"dock",f"{DA} standing quietly in the prisoners dock of the Old Bailey in 1780, his hands resting on the ledge before him, scattered herbs and vinegar on the ledge, calm and composed, a crowd of faces staring at him, {O}Joseph Wright of Derby"),
(8,77,"mirror",f"Over the prisoners dock of an old courtroom a large tilted mirror throws light down upon {DA}, his reflection pale in the glass, shadowy courtroom beyond, eerie light, {OB}Joseph Wright of Derby"),
(8,79,"witnesses",f"In the corner of a crowded courtroom, {LU} pressed close to her father {MA}, her hand drawn through his arm, her face full of dread and pity fixed on the prisoner, everyone looking at them, {O}George Romney"),
(8,82,"jerry",f"{J} in the crowd of a courtroom sucking the rust off his fingers, leaning to whisper to a coarse spectator beside him, close view of their faces, wigs and gowns blurred behind, {O}William Hogarth"),
(8,88,"lifeinhand",f"{JU} leaning back in his high seat and looking steadily at the prisoner in the dock below, the whole court silent, scarlet and shadow, a long diagonal across the courtroom, {OB}John Singleton Copley"),
(9,3,"attorney",f"The Attorney-General in a powdered wig and black silk gown standing to address the jury in the Old Bailey, one arm raised, jurors in a wooden box listening, {DA} in the dock in shadow behind, {O}William Hogarth"),
(9,4,"blueflies",f"A buzzing crowd in the public gallery of an old courtroom leaning forward and whispering toward the prisoners dock, a sea of eager cruel faces, close crowded view, {OB}James Ensor"),
(9,6,"barsad",f"A sly handsome spy in a fine coat in the witness box of the Old Bailey swearing his testimony, one hand raised, smug and shifty, a stout barrister glaring at him, {O}William Hogarth"),
(9,21,"lorry",f"{LO} standing in the witness box of a crowded courtroom, troubled, looking across at the prisoner in the dock, wigged barristers below, cool grey daylight, {O}Johann Zoffany"),
(9,44,"lucierises",f"{LU} standing up in a crowded courtroom to give evidence, her father {MA} rising with her and keeping her hand in his arm, all eyes on her, soft light falling on her golden curls, {O}George Romney"),
(9,66,"packet",f"Night on the deck of a small sailing packet crossing the Channel in 1775, a frail white-haired old man lying on a makeshift bed near the cabin steps, a young girl with golden curls kneeling beside him, a kind young gentleman with dark hair tied back helping to shield him from the wind, a lamp swinging, dark sea, {OB}J. M. W. Turner"),
(9,101,"blank",f"{MA} in the witness box, quiet and grave, a far-off haunted look in his eyes as he says his mind is a blank, the courtroom hushed, dim light, close view of his face, {O}Rembrandt"),
(9,111,"likeness",f"Two young men in a London courtroom looked at side by side: {DA} in the dock and {CA} who has taken off his wig, the two strikingly alike in feature, spectators gaping between them, {O}Joseph Wright of Derby"),
(9,112,"stryver",f"{ST} on his feet addressing the jury with great energy, fists on the table, papers flying, red-faced and loud, jurors listening, {O}William Hogarth"),
(9,115,"ceiling",f"{CA} lounging back on the barristers bench with his hands in his pockets looking up at the ceiling of the courtroom, idle and careless, while the court bustles around him, {O}Henry Raeburn"),
(9,117,"faint",f"In a crowded courtroom {LU} has fainted, her head dropped on the breast of her father {MA}, people turning, a young barrister with untidy dark hair calling out for help, a sudden stir, {OB}Jean-Baptiste Greuze"),
(9,141,"pies",f"The dim crowded stone passages below the Old Bailey, rough men eating mutton pies and drinking ale, {J} dozing on a bench, lanterns and smoky gloom, {O}Adriaen Brouwer"),
(9,153,"acquitted",f"A crowd pouring out of the Old Bailey at night with a great noise like a flood, {J} pushed along among them, torches and lanterns, the dark mass of Newgate behind, {OB}Gustave Dore"),
(10,3,"passages",f"The dimly lighted stone passages of the Old Bailey at night, {MA}, {LU}, {LO} and {DA} standing together around the newly released young man, a single lamp, the last of the crowd straining away, {O}Rembrandt"),
(10,5,"goldenthread",f"{LU} gently taking the arm of her father {MA}, whose face darkens with a black brooding, she charming him back with a tender look, warm lamplight on them both in a dark passage, {O}Jean-Baptiste Greuze"),
(10,6,"stryverthanks",f"{ST} squaring himself at {DA} in a lamp-lit passage, loud and pleased with himself, the young man thanking him warmly, an elderly banker squeezed out of the group, {O}William Hogarth"),
(10,28,"frozenlook",f"{MA} frozen in a very curious look at the young man before him, an intent look deepening into a frown of dislike, distrust and fear, his daughter at his side, deep shadows, close view, {OB}Francisco Goya"),
(10,36,"double",f"Two young men alone in a dark stone passage at night, {CA} leaning against the wall watching {DA}, the lamps nearly out, their faces alike in feature and unlike in manner, {O}Joseph Wright of Derby"),
(10,60,"sedan",f"{LO} bustling into a sedan chair by lamplight outside the Old Bailey and being carried off by two chairmen, a young barrister smelling of port wine watching him go, night street, {O}Thomas Rowlandson"),
(10,68,"tavern",f"A little room in an old Fleet Street tavern at night, {DA} at a table with a good plain dinner and a bottle of wine, {CA} sitting opposite with his own bottle of port, candles, dark panelling, {O}William Hogarth"),
(10,82,"glass",f"In a candle-lit tavern room {CA} flinging his wine glass over his shoulder against the wall where it shivers to pieces, looking his companion full in the face, a dramatic moment, {OB}Francisco Goya"),
(10,125,"looking",f"{CA} alone in a tavern room late at night, standing with a candle before a small mirror on the wall, looking hard at his own face, bitter and sad, deep shadow, {OB}Rembrandt"),
(10,126,"asleep",f"{CA} fallen asleep on his arms at a tavern table, his hair straggling over the table among empty bottles, a guttering candle dripping a long winding-sheet of wax upon him, {O}Joseph Wright of Derby"),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, text, letters, words, signature, watermark, frame, border"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","")} for e,c,s,p in S]
json.dump({"note":"Book II round 1: chapters I-IV (ep07-10)","tail":T,"slots":slots},open('/home/claude/cities/mj-b2r1.json','w'),indent=1,ensure_ascii=False)
# group pastes by chapter, <=6 per paste
pastes=[];names={7:"I · Five Years Later",8:"II · A Sight",9:"III · A Disappointment",10:"IV · Congratulatory"}
for e in (7,8,9,10):
    ss=[s for s in slots if s['ep']==e]; k=(len(ss)+5)//6; size=(len(ss)+k-1)//k
    for i in range(k):
        g=ss[i*size:(i+1)*size]
        text='{'+', '.join(s['prompt'].replace(',','\\,') for s in g)+'}'+T
        assert len(text)<4096,len(text)
        pastes.append({"id":"b2r1-%d-%d"%(e,i+1),"label":"Ch %s · %d scenes: %s"%(names[e],len(g),", ".join(s['slot'].split('-',1)[1] for s in g)),"text":text,"chars":len(text)})
for n,p in enumerate(pastes,1): p['n']=n; p['of']=len(pastes)
b=[{"stave":"Book the Second · Round 1 · Chapters I–IV","hand":"%d scenes, a painter per scene; faces written from the reference portraits"%len(slots),"pastes":pastes}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[ (p['id'],p['chars']) for p in pastes])

import json
exec(open('/home/claude/cities/b2r1.py').read().split('S=[')[0])
RM="a small sinewy French road-mender in a blue cap and rags"
DF="a bull-necked martial-looking Frenchman of thirty with short black curly hair, in a coarse waistcoat with shirtsleeves rolled up"
MD="a stout dark Frenchwoman of forty with a steady watchful face and heavy rings, knitting"
BS="a sly handsome English spy of forty in a fine riding coat, with a hooked nose and a too-pleasant smile"
S=[
(19,4,"streets",f"{CA} wandering alone through the empty streets of Soho at dawn, a solitary figure in a black coat lingering near a quiet street corner, grey morning light, {OB}Atkinson Grimshaw"),
(19,26,"declaration",f"{CA} standing before {LU} in a quiet London drawing room, pale and earnest, his hand on his heart, she seated and moved to tears, soft afternoon light, {O}Jean-Baptiste Greuze"),
(19,39,"tears",f"{LU} weeping with her face in her hands in a quiet drawing room, {CA} standing apart at the window with his head bowed, long afternoon light, {O}George Romney"),
(19,53,"farewell",f"{CA} at the door of a London drawing room turning back for a last look at {LU}, a grave tender face, she standing by the window, {OB}Henry Raeburn"),
(20,4,"twostreams",f"{J} sitting on his stool outside a London bank with a straw in his mouth, {YJ} beside him, two great streams of people flowing east and west along Fleet Street in 1781, {O}Thomas Rowlandson"),
(20,23,"hearse",f"A rowdy London crowd bawling and hissing round a dingy hearse and mourning coach in a narrow street in 1781, a jeering mob pressing in, {O}William Hogarth"),
(20,49,"mob",f"A disorderly London mob in 1781 riding on top of a funeral coach and hearse, tradesmen hurriedly shutting up their shops, beer pots and pipes waved in the air, {O}Thomas Rowlandson"),
(20,52,"churchyard",f"A crowded old London churchyard at Saint Pancras in 1781, a ragged mob gathered round a grave, the old church tower behind, a cloudy afternoon, {O}William Hogarth"),
(20,94,"evening",f"A poor London lodging at evening, {J} sullenly watching {MC} at the table, {YJ} being sent to bed, a single candle, {O}William Hogarth"),
(20,97,"fields",f"Three men with sacks and spades walking along a dark country road beyond the last lamps of London at night, a small boy creeping after them in the shadows, {OB}Joseph Wright of Derby"),
(20,99,"gate",f"A small boy crouching at a corner of an iron churchyard gate at night, peeping through the bars at three shadowy men digging among the gravestones by a dim lantern, the church tower against clouds, {OB}Joseph Wright of Derby"),
(20,102,"race",f"A terrified small boy with spiky black hair running hard down a dark London street at night, an imagined coffin hopping after him in the shadows, eerie and comic, {OB}Henry Fuseli"),
(20,121,"fleetstreet",f"{J} and {YJ} walking side by side along sunny crowded Fleet Street in the morning, the boy carrying the stool under his arm and looking up at his father with a sly grin, {O}Thomas Rowlandson"),
(21,3,"earlydrinking",f"A dark Paris wine-shop at six in the morning, sallow ragged men drinking sour wine at rough tables, low talk, grey light at the door, {O}Adriaen Brouwer"),
(21,7,"dustymen",f"Two dusty men walking under a hot noon sun into a poor narrow Paris street, a mender of roads in a blue cap beside a bull-necked man, ragged people watching from doorways, {O}Jean-Francois Millet"),
(21,18,"wine",f"{MD} setting a glass of wine before {RM} who doffs his blue cap to her, in a dim Paris wine-shop, her husband watching, {O}Gustave Courbet"),
(21,58,"telling",f"{RM} telling his story to four grim Frenchmen gathered round him in a garret room, the men leaning in with dark revengeful faces, a single shaft of light, {OB}Georges de La Tour"),
(21,62,"soldiers",f"A tall prisoner with his arms bound being marched down a hillside road at sunset between six soldiers, a road-mender by his heap of stones watching, long shadows, {OB}Francisco Goya"),
(21,71,"cage",f"A French village at evening, the villagers looking up in fear toward a dark iron cage on the hill, the church tower, the fountain below, distant and solemn, {O}Jean-Francois Millet"),
(21,140,"garret",f"A worn mender of roads asleep on a straw pallet in a bare Paris garret at night, a guttering candle, the roof slanting low, {O}Jean-Baptiste-Simeon Chardin"),
(21,153,"versailles",f"The King and Queen of France in a gilded carriage passing through a cheering crowd in the gardens of Versailles, a small ragged mender of roads in a blue cap waving his cap and shouting among the crowd, {O}Hubert Robert"),
(22,3,"homeward",f"A public coach crawling along a starlit country road toward the gates of Paris at night, a tiny figure in a blue cap toiling along the road behind, the great city glowing on the horizon, {O}Claude-Joseph Vernet"),
(22,5,"barrier",f"A coach halted at a gate of Paris at night under lanterns, soldiers examining papers, {DF} and {MD} looking out of the window, {OB}Joseph Wright of Derby"),
(22,27,"midnight",f"{MD} counting the small coins of the day at her counter in a closed Paris wine-shop at midnight, her husband pacing with his pipe, a single candle, deep shadow, {OB}Georges de La Tour"),
(22,81,"rose",f"{MD} knitting at noon in her wine-shop with a red rose lying beside her, customers shying away from her, sunlight through the open door, {O}Gustave Courbet"),
(22,105,"spy",f"{BS} entering a Paris wine-shop and leaning on the counter smiling at {MD}, who knits on with a red rose pinned in her head-dress, customers slipping out, {O}Gustave Courbet"),
(22,197,"news",f"{DF} behind the counter of his wine-shop, shaken, his pipe trembling, as a smiling spy speaks to him, {MD} knitting steadily without looking up, {OB}Honore Daumier"),
(22,226,"drums",f"A poor Paris street at nightfall, the people of Saint Antoine sitting on door-steps and window-ledges, women knitting in the dusk, church bells ringing and distant military drums, a dark mood gathering, {OB}Honore Daumier"),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","")} for e,c,s,p in S]
json.dump({"note":"Book II round 4: chapters XIII-XVI (ep19-22)","tail":T,"slots":slots},open('/home/claude/cities/mj-b2r4.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b2r4-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Second · Round 4 · Chapters XIII–XVI","hand":"%d scenes; each paste opens with one white canvas"%len(slots),"pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[(p['n'],p['chars']) for p in out])

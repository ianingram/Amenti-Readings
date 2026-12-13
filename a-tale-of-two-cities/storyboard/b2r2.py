import json
exec(open('/home/claude/cities/b2r1.py').read().split('S=[')[0])
PR="a tall wild red-faced Englishwoman of forty with a mass of fiery red hair under a tight odd bonnet, in a plain dark dress"
MQ="a haughty French marquis of sixty, handsomely dressed in pale silk and lace, with a face like a fine pale mask, thin pinched nostrils and straight dark brows"
DF="a bull-necked martial-looking Frenchman of thirty with short black curly hair, in a coarse waistcoat with shirtsleeves rolled up"
GA="a tall gaunt ragged Frenchman in a nightcap"
RM="a small sinewy French road-mender in a blue cap and rags"
S=[
(11,6,"drinking",f"A London lawyers chambers in 1780 late at night, {ST} sprawled on a sofa with a wet towel on his head, {CA} hunched at a paper-strewn table working through briefs by candlelight, punch bowls and bottles everywhere, {O}William Hogarth"),
(11,15,"wakened",f"A tavern room before dawn, a drawer stirring the fire to wake {CA} who has slept in his clothes on a chair, grey light at the window, empty bottles, {O}Thomas Rowlandson"),
(11,20,"chambers",f"A dingy room in the Temple lined with books and littered with papers, a blazing fire, a kettle steaming on the hob, a table shining with wine, brandy, rum, sugar and lemons in the midst of the wreck of papers, {O}Jean-Baptiste-Simeon Chardin"),
(11,27,"towels",f"{CA} with wet towels folded on his head, sitting at a table covered in legal papers, sullen and haggard, dipping his pen, candlelight on his face, {OB}Henry Fuseli"),
(11,36,"lion",f"The lion and the jackal: {ST} lying on his back on a sofa taking papers handed to him by {CA}, who stands with towels on his head, firelight between them, comic and sad, {O}William Hogarth"),
(11,88,"staircase",f"{CA} going down a dark staircase at dawn, {ST} at the top holding a candle, cold daylight looking in through grimy windows, ashes and dust, {O}Rembrandt"),
(11,89,"terrace",f"{CA} standing alone on a silent terrace of the Temple at dawn, gazing out over the river with tears in his eyes, a mirage of gardens and fountains faint in the mist beyond him, {OB}Caspar David Friedrich"),
(11,90,"sunrise",f"A sad sunrise over the roofs and chimneys of London in 1780, a lone figure in a black gown falling asleep on a heap of a bed in a high neglected room, pale light, {O}John Constable"),
(12,5,"sohocorner",f"A quiet street corner near Soho Square in London in 1780, a large old stiff brick house with a plane-tree in the yard behind, sunny Sunday afternoon, a forge and quiet lodgings, a few strollers, {O}Canaletto"),
(12,7,"giant",f"A dim old London hallway with a golden arm of a giant goldbeaters sign jutting from the wall, a stiff staircase, a little quiet courtyard beyond with a plane-tree, peaceful Sunday light, {O}Johannes Vermeer"),
(12,20,"rooms",f"Three bright rooms in a London house in 1780 with their doors open one into another, {LO} standing alone in the summer light looking at the pretty things Lucie has made, a sewing table, flowers, a lonely bench with shoemaking tools in the corner, {O}Johannes Vermeer"),
(12,59,"pross",f"{PR} standing hands on hips in a London parlour and talking fiercely to {LO}, who listens with patient amusement, summer light from a window, {O}William Hogarth"),
(12,121,"bonnet",f"{PR} taking the bonnet off {LU} at the top of a stair and smoothing her golden hair with fierce tenderness, {MA} watching fondly behind, warm afternoon light, {O}Jean-Baptiste Greuze"),
(12,124,"planetree",f"A summer evening in a little London garden under a great plane-tree, {MA}, {LU}, {LO} and {DA} sitting round a small table with wine, the air heavy and oppressive before a storm, {O}Thomas Gainsborough"),
(12,145,"raindrops",f"Under a plane-tree as the first large raindrops fall, {MA} rising suddenly with his hand to his head, pale and shaken, his daughter alarmed, {DA} turning to him, a darkening sky, {OB}Henry Fuseli"),
(12,148,"window",f"A sultry night at an open window in Soho, {LU}, {MA}, {DA} and {CA} sitting in the dark looking out at the coming storm, the street below loud with echoing footsteps, {O}Joseph Wright of Derby"),
(12,175,"storm",f"A great thunderstorm over the rooftops of Soho in 1780, lightning splitting the sky, rain roaring, a single window lit with figures watching, {OB}J. M. W. Turner"),
(12,176,"lantern",f"After the storm at one in the morning, {J} high-booted and holding a lantern, escorting {LO} home through the empty wet streets of London, the dome of Saint Pauls against clearing sky, {O}Atkinson Grimshaw"),
(13,3,"chocolate",f"In a gorgeous gilded Paris salon in 1780, a fat powdered great lord in silk receiving his morning chocolate from four servants blazing with gold lace, one carrying the pot, one the cup, one the napkin, mirrors and chandeliers, {O}Jean-Honore Fragonard"),
(13,10,"reception",f"A crowded reception in the gilded rooms of a great lords hotel in Paris in 1780, perfectly dressed courtiers, abbes and ladies in powdered hair and silks bowing and flattering, chandeliers and mirrors, {O}Antoine Watteau"),
(13,19,"slaves",f"A fat powdered great lord in silk passing affably through a gilded salon, bowing courtiers in silk and lace pressing forward on either side, a whisper here, a wave of the hand there, {O}Jean-Honore Fragonard"),
(13,25,"marquis",f"{MQ} standing apart at a gilded reception in Paris, a hat under his arm and his snuff-box in his hand, a cold cruel look as he takes his leave, courtiers behind, {OB}Jacques-Louis David"),
(13,27,"carriage",f"A grand carriage drawn by galloping horses dashing recklessly through narrow Paris streets in 1780, poor people scattering and snatching children out of the way, a cobbled street, {OB}Eugene Delacroix"),
(13,37,"fountain",f"A crowd gathered round a small public fountain in a Paris square, a tall man in a nightcap kneeling over a small bundle on the cobbles, a halted grand carriage, horses rearing, people staring at the nobleman inside, {OB}Jacques-Louis David"),
(13,41,"watching",f"{MQ} leaning from the window of his carriage looking at the poor crowd of Paris as if they were rats, the crowd silent and watchful, sullen faces, {OB}Francisco Goya"),
(13,48,"defarge",f"{DF} arriving and taking {GA} by the shoulder as the man sobs against him, at a public fountain, a crowd watching, grey light, {O}Jean-Baptiste Greuze"),
(13,61,"coin",f"{MQ} tossing a gold coin out of his carriage window onto the cobbles, and a coin flying back in through the window at him, a crowd at a fountain, {OB}Francisco Goya"),
(13,65,"knitting",f"A stout dark Frenchwoman with a steady face sitting knitting by a fountain in a Paris street, looking the haughty marquis full in the face as his carriage pulls away, {O}Gustave Courbet"),
(14,3,"landscape",f"A beautiful French landscape at evening in 1780 with the corn bright but thin, patches of poor rye and peas, a dusty road climbing a steep hill, low golden sun, {O}Jean-Francois Millet"),
(14,4,"hill",f"A heavy French travelling carriage drawn by four post-horses with two postilions toiling up a steep hill at sunset, the red glow of the setting sun on the haughty face inside, dust, {O}George Stubbs"),
(14,11,"village",f"A poor French village street at dusk in 1780 with a poor fountain, a tannery, a tavern and a post-house, gaunt villagers gathered at the fountain, a church tower and a castle on the hill above, {O}Jean-Francois Millet"),
(14,14,"roadmender",f"{RM} cap in hand before a halted grand carriage in a poor French village, pointing up the hill, submissive faces of the villagers around him, {MQ} looking down from the carriage, {O}Jean-Baptiste Greuze"),
(14,53,"burialground",f"A poor little burial-ground on a steep French hillside at twilight, a rough wooden Cross with a gaunt carved figure of Christ, a carriage passing on the road, {O}Jean-Francois Millet"),
(14,66,"petition",f"A young ragged French widow who looks old, kneeling in the road and clasping her hands up toward a passing carriage at dusk, a little burial-ground behind her, {OB}Jean-Baptiste Greuze"),
(14,71,"night",f"A dusty ragged toil-worn group of French villagers at their little fountain under the stars on a warm summer night, a few lights in the cottages, a dark castle on the hill above, {O}Jean-Francois Millet"),
(14,72,"chateau",f"A great stone chateau with a high-roofed house and many over-hanging trees in deep shadow at night, a carriage drawing up at the steps, torches, {OB}Hubert Robert"),
]
T=" --ar 16:9 --no photograph, photo, film still, cinematic, photorealistic, 3d render, blood, gore, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":c,"prompt":p.replace("'","")} for e,c,s,p in S]
json.dump({"note":"Book II round 2: chapters V-VIII (ep11-14)","tail":T,"slots":slots},open('/home/claude/cities/mj-b2r2.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b2r2-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d scenes: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Second · Round 2 · Chapters V–VIII","hand":"%d scenes; each paste opens with one white canvas"%len(slots),"pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print(len(slots),[(p['n'],p['chars']) for p in out])

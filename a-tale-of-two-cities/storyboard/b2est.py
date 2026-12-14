import json
F=lambda p,h: f"a finished oil painting in the manner of {p}, {h}"
N=", wide establishing view, no close faces, figures small in the distance, "
S=[
(8,"oldbailey","The Old Bailey courthouse and the grim walls of Newgate Prison in London on a raw grey morning in 1780, seen from far down the street, carts and early crowds tiny below"+N+F('Samuel Scott','silvery grey London light, crisp architecture, muted river tones')),
(9,"courtexterior","The great stone front of the Old Bailey at midday in 1780 under a heavy summer sky, crowds massed at its doors, coaches waiting, the dome of Saint Pauls far behind"+N+F('Canaletto','clear precise architecture, luminous sky, tiny lively figures')),
(10,"nightcourt","The Old Bailey at night after a trial in 1780, a few lanterns in the dark street, the crowd dispersing into fog, black walls of Newgate looming"+N+F('Atkinson Grimshaw','wet gaslit stone, cold moonlit blues, amber reflections')),
(11,"temple","The Temple in London at night in 1780, old brick lawyers chambers round a dark courtyard, a single lit window high up, the Thames glinting beyond"+N+F('Thomas Girtin','broad watery washes, deep night blues, simple massive buildings')),
(13,"hotel","A great Paris nobleman's hotel in 1780 seen from its courtyard gates, gilded carriages arriving in a stream, footmen with torches, the façade blazing with candlelight against dusk"+N+F('Francesco Guardi','flickering brushwork, shimmering light, tiny animated figures')),
(15,"chateauhill","A heavy stone chateau on a dark wooded hill above a poor French village at nightfall in 1780, the last red light behind it, a carriage winding up the road far below"+N+F('Claude-Joseph Vernet','luminous evening sky, dark silhouettes, glowing horizon')),
(16,"cambridge","The colleges of Cambridge and the river Cam on a bright summer morning in 1781, punts and willows, a lone scholar crossing a bridge"+N+F('Paul Sandby','fresh clear watercolour-like light, neat architecture, gentle greens')),
(17,"templenight","The Temple gardens and the river at night in 1781, chambers with a few lit windows, fog on the Thames, a solitary walker far off"+N+F('J. M. W. Turner','dissolving misty light, moonlit fog, vague luminous forms')),
(21,"saintantoine","The poor quarter of Saint Antoine in Paris at dawn in 1781, narrow crooked streets, a wine-shop on a corner, the dark towers of the Bastille rising over the rooftops"+N+F('Hubert Robert','golden hazy light, crumbling grand architecture, small figures')),
(24,"sohomorning","A quiet street corner in Soho on a bright wedding morning in 1781, a tall plane-tree over a brick house, sunlight on the cobbles, a carriage waiting at the door"+N+F('Thomas Malton','precise sunny Georgian architecture, clear shadows, tiny figures')),
(25,"sohodawn","A quiet Soho street corner at early dawn in 1781 after nine anxious days, pale light on the brick house and the plane-tree, the street empty"+N+F('John Constable','fresh dewy light, broken flickering touches, clouded morning sky')),
(26,"homecoming","A London street at sunset in 1781, a travelling carriage arriving at a brick house under a plane-tree, the newly married pair home again, warm evening light"+N+F('Thomas Gainsborough','feathery brushwork, golden evening glow, soft green shadows')),
]
T=" --ar 16:9 --no close-up, portrait, faces, photograph, photo, film still, cinematic, photorealistic, 3d render, text, letters, words, signature, watermark, frame, border"
DIV="a plain blank white canvas\\, completely empty\\, pure white"
slots=[{"slot":"ch%02d-%s"%(e,s),"ep":e,"cue":1,"prompt":p.replace("'","")} for e,s,p in S]
json.dump({"note":"Book II establishing shots, one opener for each chapter that lacked one (cue 1)","tail":T,"slots":slots},open('/home/claude/cities/mj-b2est.json','w'),indent=1,ensure_ascii=False)
def txt(g): return '{'+', '.join([DIV]+[s['prompt'].replace(',','\\,') for s in g])+'}'+T
pastes=[];cur=[]
for s in slots:
    if len(cur)>=8 or len(txt(cur+[s]))>4000: pastes.append(cur); cur=[]
    cur.append(s)
pastes.append(cur)
out=[{"id":"b2est-%d"%n,"n":n,"of":len(pastes),"label":"white canvas + %d establishing shots: %s"%(len(g),", ".join(s['slot'] for s in g)),"text":txt(g),"chars":len(txt(g))} for n,g in enumerate(pastes,1)]
b=[{"stave":"Book the Second · establishing shots","hand":"12 wide openers, no faces, one for each chapter that began on a crowd or a face","pastes":out}]
json.dump(b,open('/home/claude/cities/board.json','w'),ensure_ascii=False)
h=open('/home/claude/cities/index.html').read(); i=h.index('const D=')+8; j=h.index(';\nconst esc')
open('/home/claude/cities/index.html','w').write(h[:i]+json.dumps(b,ensure_ascii=False)+h[j:])
print([(p['n'],p['chars']) for p in out])

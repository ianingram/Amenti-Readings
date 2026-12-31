# Song two: the guitar solo between Juliet and Romeo, bars 17-20 over Am Dm Am E (Ian, 31 Dec 2026: "we need some soloing here,
# after to thee I would fly"). The song's own Spanish guitar; A minor, with G sharp over the E so it leans into Romeo's A minor.
# python3 solo.py OUT_DIR   -> solo-a.wav, solo-b.wav, solo.json (needs the guitar of fakebook/sprites.py)
import sys; OUT=sys.argv[1]; sys.argv=['x',OUT]
p=open('/home/claude/amenti-readings/rhyme-studio/fakebook/sprites.py').read(); exec(p[:p.index("draw('draw-a'")])
BEAT=60/104
# (beat, notes, length in beats, strength)
A=[(63.25,[69],.3,.5),(63.5,[72],.3,.55),(63.75,[74],.3,.62),
   (64,[72,76],1.6,.9),(65.5,[74],.55,.62),(66,[72],1.1,.72),(67,[69],.55,.58),(67.5,[72],.55,.62),
   (68,[69,74],1.1,.84),(69,[77],.55,.8),(69.5,[76],.55,.66),(70,[74],1.1,.74),(71,[72],.55,.6),(71.5,[69],.9,.56)]
B=[(72,[76],.55,.7),(72.5,[79],.55,.78),(73,[76,81],1.1,.98)]+[(74+i*.25,[m],.3,v) for i,(m,v) in enumerate(((81,.8),(79,.7),(76,.7),(74,.66),(76,.74),(74,.64),(72,.66),(69,.62)))]+\
  [(76,[71],.55,.8),(76.5,[72],.55,.64),(77,[71],.55,.68),(77.5,[68],.55,.66),(78,[64],.55,.68),(78.5,[68],.55,.64),(79,[71],.55,.72),(79.5,[74],.55,.78),(80,[69,72],2.6,.62)]
# the second solo, between Romeo's two verses, bars 35-38 over Am Dm Am E (Ian, 31 Dec 2026: "also put another solo"): hotter, picado
# runs and rolling arpeggios, up to a high C; it ends on the chord that "Hark!" lands on.
r16=lambda b,ms,v=.7: [(b+i*.25,[m],.3,v*(1.12 if i%4==0 else 1)) for i,m in enumerate(ms)]
C=r16(134,(64,67,69,72,74,76,79,81),.6)+[(136,[76,81],1.1,.98),(137,[84],.55,.86),(137.5,[81],.5,.7)]+r16(138,(79,81,79,76))+[(139,[74],.5,.7),(139.5,[76],.5,.72),
   (140,[74,77],1.1,.92)]+r16(141,(77,76,74,72))+[(142,[74],.5,.7),(142.5,[77],.5,.76),(143,[81],.5,.84),(143.5,[79],.5,.72)]
E_=r16(144,(69,72,76,81,84,81,76,72,69,72,76,81),.72)+r16(147,(84,81,79,76),.76)+[(148,[71,76,80],1.1,1.)]+r16(149,(80,76,74,71),.74)+[(150,[68],.5,.72),(150.5,[71],.5,.72),(151,[74],.5,.78),(151.5,[76],.5,.84),(152,[69,72,76],2.6,.42)]
import json
res=[]; rng=np.random.default_rng(31); ys=[]
for name,N in (('a',A),('b',B),('c',C),('d',E_)):
    b0=N[0][0]; y=np.zeros(int((N[-1][0]-b0+4.5)*BEAT*SR),np.float32); t0=.08
    for b,ms,d,v in N:
        for k,m in enumerate(ms): G.pick(y,t0+(b-b0)*BEAT+k*.014+(0 if b%1==0 else rng.uniform(-.008,.008)),m,v*(1 if k==len(ms)-1 else .7)*rng.uniform(.95,1.05),dur=d*BEAT*1.15)
    ys.append((name,hp(room(pan(y.astype(float),.18),.3,1.1,5000),90),t0,b0))
g=10**(-16/20)/max(np.sqrt(np.convolve(z.mean(1)**2,np.ones(5292)/5292,'same').max()) for _,z,_,_ in ys)      # one level for both halves
for name,z,t0,b0 in ys:
    z=z*g; e=np.abs(z).max(1); z=z[:np.flatnonzero(e>.0012)[-1]]; sf.write(OUT+'/solo-%s.wav'%name,z,SR); at={'a':64.,'b':72.,'c':136.,'d':144.}[name]; res.append(dict(id='solo-'+name,beat=at,anchor=round(t0+(at-b0)*BEAT,4),len=round(len(z)/SR,3))); print(res[-1],'peak',round(float(np.abs(z).max()),2))
json.dump(res,open(OUT+'/solo.json','w'))

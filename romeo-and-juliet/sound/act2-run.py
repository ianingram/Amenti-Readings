import json, sys
sys.path.insert(0,'/tmp/rjmix'); from mix import *
R=json.load(open('/tmp/a2/res.json'))
F={}
for x in R: F.setdefault((x['ep'],x['n']),{})[x['ci']]=x['f']
rg=np.random.default_rng(7)
def gap(prev,cur,sd_before):
    if sd_before: return float(rg.uniform(0.9,1.6))
    if prev==cur: return float(rg.uniform(0.6,1.0))
    return float(rg.uniform(0.28,0.75))
def plan_for(ep,placefn,sdgap):
    E=json.load(open(f'/home/claude/Amenti-Readings/romeo-and-juliet/ep{ep:02d}.json')); P=[]; prev=None; sd=False
    for q in E['cues']:
        if q['role']=='Stage directions':
            P.append(dict(n=q['n'],kind='sd',gap=sdgap(q['text']))); sd=True; continue
        fs=F[(ep,q['n'])]; P.append(dict(n=q['n'],kind='line',role=q['role'],files=[fs[k] for k in sorted(fs)],place=placefn(q),gap=gap(prev,q['role'],sd)))
        prev=q['role']; sd=False
    return P
def sdg(t):
    t=t.lower()
    if 'exit' in t or 'exeunt' in t: return 1.6
    if 'climbs' in t: return 2.2
    if 'enter' in t: return 0.6
    return 0.2
# ── Act II Scene 1
p6=plan_for(6,lambda q:{'Chorus':'narrator','Romeo':'near'}.get(q['role'],'call' if q['n'] in (10,13) else 'near'),sdg)
m6,d6,pk6=build(p6,'/tmp/ii1/nobed-ep06.mp3',bed=None,bed_db=-34,
  bed_env=lambda M,T:[(0,0),(M[5]-1,0),(M[5]+2,1),(T-3,1),(T,0)],
  score='/tmp/rjmix/score-lovers.mp3',score_db=-31,score_env=lambda M,T:[(0,0),(1.5,1),(M[4]-1,1),(M[5]+3,0),(T,0)])
print('ep06',d6,pk6,m6)
# ── Act II Scene 2
def pl7(q): return {'Romeo':'near','Juliet':'above','Nurse':'far'}[q['role']]
p7=plan_for(7,pl7,sdg)
m7,d7,pk7=build(p7,'/tmp/ii1/nobed-ep07.mp3',bed=None,bed_db=-33,
  score='/tmp/rjmix/score-lovers.mp3',score_db=-31,
  score_env=lambda M,T:[(0,0),(2,.55),(M[4]-2,.45),(M[6]-1,1),(M[10],1),(M[12],0),(M[60],0),(M[62],.6),(M[66],1),(T-1,1),(T,0)])
print('ep07',d7,pk7,m7[:8],m7[-4:])
json.dump({'6':m6,'7':m7,'d6':d6,'d7':d7},open('/tmp/ii1/marks.json','w'))

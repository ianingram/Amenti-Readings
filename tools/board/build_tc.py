"""Two Cities production board for one chapter: the pictures chosen (in reading order, with timing and sound)
and the paintings on the Media Door that are not placed. python3 build_tc.py <ep> <out.html>"""
import json,re,subprocess,os,sys,io,base64,pathlib,urllib.parse
from PIL import Image
ROOT=pathlib.Path(__file__).resolve().parents[2]; W=ROOT/'a-tale-of-two-cities'
EPS=[int(x) for x in sys.argv[1].split(",")]; OUT=sys.argv[2]
DOOR='https://amenti-media.ingram-ian.workers.dev/'; ART=DOOR+'m/a-tale-of-two-cities/site/art/'
CACHE='/tmp/tcboard'; os.makedirs(CACHE,exist_ok=True)
def get(url):
    f=CACHE+'/'+re.sub(r'[^A-Za-z0-9._-]','_',url.split('/m/')[-1])
    if not os.path.exists(f): subprocess.run(['curl','-sf','--retry','2','-m','90','-o',f,url])
    return f if os.path.exists(f) else None
def dur(q):
    if q.get('audio'):
        f=get(q['audio'])
        if f: return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    return len((q.get('text') or '').split())/2.5
def fmt(v):
    if v is None: return ''
    if isinstance(v,str): return v
    if isinstance(v,dict): return (v.get('key') or 'off')+(' at “'+v['at']+'”' if v.get('at') else '')
    if isinstance(v,list): return '; '.join(fmt(x) for x in v)
    return str(v)
ROM=['']+'I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV XXVI XXVII XXVIII XXIX XXX XXXI XXXII XXXIII XXXIV XXXV XXXVI XXXVII XXXVIII XXXIX XL XLI XLII XLIII XLIV XLV'.split()
def board(EP,idx):
    A=json.load(open(W/'art.json')); e=json.load(open(W/f'ep{EP:02d}.json')); cues={q['n']:q for q in e['cues']}
    T={};t=0
    for q in e['cues']: T[q['n']]=(t,dur(q)); t+=T[q['n']][1]
    def start(s):
        t0,d=T[s['from']]
        if s.get('at'):
            tx=re.sub(r'\s+',' ',cues[s['from']]['text']); return t0+d*max(0,tx.find(s['at']))/len(tx)
        return t0
    TW,TH,COLS=240,135,10
    def thumbimg(url):
        f=get(url)
        if not f: return None
        return Image.open(f).convert('RGB').resize((TW,TH),Image.LANCZOS)
    def sprite(ths):
        rws=max(1,(len(ths)+COLS-1)//COLS); sp=Image.new('RGB',(COLS*TW,rws*TH))
        for i,th in enumerate(ths): sp.paste(th,((i%COLS)*TW,(i//COLS)*TH))
        b=io.BytesIO(); sp.save(b,'JPEG',quality=72); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode(),rws
    sc=sorted(A['episodes'][str(EP)],key=lambda s:(start(s),bool(s.get('at'))))
    rows=[];ths=[];placed=set()
    for i,s in enumerate(sc):
        st=start(s); en=start(sc[i+1]) if i+1<len(sc) else t
        N=len(s['images']); q=cues[s['from']]
        snd=[x for x in [('score: '+fmt(q['score'])) if 'score' in q else '',('room: '+q['bed']) if q.get('bed') else '',('sounds: '+fmt(q['sfx'])) if q.get('sfx') else ''] if x]
        for j,im in enumerate(s['images']):
            placed.add(im); url=ART+im; th=thumbimg(url); ti=-1
            if th: ti=len(ths); ths.append(th)
            seg=(en-st)/N
            rows.append({'k':f'c{EP}-{im}' if EP==1 else f'c{EP}-{im}','cue':s['from'],'at':s.get('at') if j==0 else None,'first':j==0,'t':round(st+j*seg),'on':round(seg),
                         'file':im,'url':url,'mv':im.endswith('.mp4'),'cap':s.get('caption') or '','snd':snd if j==0 else [],
                         'who':q.get('role') or '','line':re.sub(r'\s+',' ',q.get('text') or '')[:260] if j==0 else '','ti':ti})
    sp1,r1=sprite(ths)
    # not placed: every painting on the door named for this chapter
    lst=json.loads(subprocess.run(['curl','-s',DOOR+f'list?prefix=a-tale-of-two-cities/site/art/ch{EP:02d}-'],capture_output=True,text=True).stdout)
    avail=sorted(x['path'].split('/')[-1] for x in lst if x['path'].endswith('.jpg') and x['path'].split('/')[-1] not in placed)
    ths=[];arows=[]
    for im in avail:
        url=ART+im; th=thumbimg(url); ti=-1
        if th: ti=len(ths); ths.append(th)
        arows.append({'k':f'a{EP}-{im}','cue':'—','at':None,'first':True,'t':0,'on':0,'file':im,'url':url,'mv':False,'cap':'not placed','snd':[],
                      'who':'available','line':'On the Media Door, not in the reading. Note where it should go, e.g. “use at cue 7, woods”.','ti':ti})
    sp2,r2=sprite(ths)
    return [{'n':2*idx+1,'roman':f'{ROM[EP]} · chosen','title':e.get('title',''),'mins':round(t/60),'sprite':sp1,'cols':COLS,'rows':r1,'pics':rows},
                      {'n':2*idx+2,'roman':f'{ROM[EP]} · available','title':'not placed','mins':0,'sprite':sp2,'cols':COLS,'rows':r2,'pics':arows}]
data={'chapters':[c for i,ep in enumerate(EPS) for c in board(ep,i)]}
e=json.load(open(W/f'ep{EPS[0]:02d}.json')); EP=EPS[0]
tpl=open(pathlib.Path(__file__).with_name('board_tpl.html')).read()
tpl=tpl.replace('Dracula · <em>Book I, The Castle</em> — production board',f'A Tale of Two Cities · <em>Chapters '+', '.join(ROM[x] for x in EPS)+'</em> — production board')
tpl=tpl.replace('Book I Production Board','Two Cities Production Board').replace("background-image:url(${c.sprite})","background-image:url('${c.sprite}')")
tpl=tpl.replace('<p class="sub">Every picture','<p class="sub">Two tabs: <b>chosen</b> — every picture in the order the reading shows it; <b>available</b> — paintings for this chapter on the Media Door that are not placed. Every picture')
open(OUT,'w').write('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'+tpl.replace('__DATA__',json.dumps(data,ensure_ascii=False)))
print([ (c['roman'],len(c['pics'])) for c in data['chapters']],os.path.getsize(OUT)//1024,'KB')

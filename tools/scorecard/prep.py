"""Group, label and attach pictures to the measured scores.
python3 prep.py scores.json imgdir tc-hero.json > works.json  (imgdir holds md5(url).img files)"""
import json,hashlib,base64,io,re,sys
from PIL import Image
A=json.load(open(sys.argv[1])); IMG=sys.argv[2]; TC=json.load(open(sys.argv[3]))
def b64(u,size):
    im=Image.open(IMG+'/'+hashlib.md5(u.encode()).hexdigest()+'.img').convert('RGB')
    W,H=size; r=max(W/im.width,H/im.height); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
    l=(im.width-W)//2; t=(im.height-H)//2; im=im.crop((l,t,l+W,t+H))
    b=io.BytesIO(); im.save(b,'JPEG',quality=72); return base64.b64encode(b.getvalue()).decode()
S='https://ianingram.github.io/Amenti-Studios/'
CFG={
 'a-tale-of-two-cities':('A Tale of Two Cities','Charles Dickens · 1859','#7a1f2b','tc','books'),
 'dracula':('Dracula','Bram Stoker · 1897','#3d2a52',S+'dracula/dracula-hero.jpg','thirds'),
 'a-christmas-carol':('A Christmas Carol','Charles Dickens · 1843','#8a6a1f','ep1','each'),
 'the-three-musketeers':('The Three Musketeers','Alexandre Dumas · 1844','#23407a','ep1','thirds'),
 'quo-vadis':('Quo Vadis','Henryk Sienkiewicz · 1896','#5b2a6e',None,'book'),
 'treasure-island':('Treasure Island','Robert Louis Stevenson · 1883','#1f5a66',S+'treasure-island/voyage/s03.jpg','thirds'),
 'the-gallic-war':('The Gallic War','Julius Caesar · c. 50 BC','#5a4636','ep1','thirds'),
 'julius-caesar':('Julius Caesar','William Shakespeare · 1599','#7a5a2a',None,'acts'),
 'romeo-and-juliet':('Romeo and Juliet','William Shakespeare · 1597','#8a2f4f',S+'romeo-and-juliet/verona-2-morning.jpg','acts'),
}
def rom(n):
    s=''
    for v,c in [(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]:
        while n>=v: s+=c; n-=v
    return s
works=[]
for w,(title,by,acc,plac,grp) in CFG.items():
    rows=A[w]
    if grp=='books':
        G=[('Book the First','Recalled to Life',1),('Book the Second','The Golden Thread',7),('Book the Third','The Track of a Storm',31)]
        for r in rows: r['g']=0 if r['n']<=6 else 1 if r['n']<=30 else 2; r['lab']=f"{G[r['g']][0]} · Chapter {rom(r['n']-G[r['g']][2]+1)}"
        groups=[[a,b] for a,b,_ in G]
    elif grp=='book':
        bs=sorted(set(r['book'] for r in rows))
        groups=[[f'Book {rom(b)}',f"Chapters {rom(min(r['n'] for r in rows if r['book']==b))}–{rom(max(r['n'] for r in rows if r['book']==b))}"] for b in bs]
        for r in rows: r['g']=bs.index(r['book']); r['lab']=f"Chapter {rom(r['n'])}"
    elif grp=='each':
        nm=['One','Two','Three','Four','Five']; groups=[[f'Stave {nm[i]}',r['title']] for i,r in enumerate(rows)]
        for i,r in enumerate(rows): r['g']=i; r['lab']=f'Stave {nm[i]}'
    elif grp=='acts':
        acts=[]
        for r in rows:
            a=re.search(r'Act ([IVX]+)',r['title']).group(1)
            if a not in acts: acts.append(a)
            r['g']=acts.index(a); r['lab']=r['title'].split(' — ')[0].replace('The Prologue · ','')
            r['title']=r['title'].split(' — ')[-1]
        groups=[[f'Act {a}',''] for a in acts]
    else:
        N=len(rows); cuts=[0,round(N/3),round(2*N/3),N]
        groups=[[f'Chapters {rom(cuts[i]+1)}–{rom(cuts[i+1])}',''] for i in range(3)]
        for i,r in enumerate(rows): r['g']=next(k for k in range(3) if i<cuts[k+1]); r['lab']=f"Chapter {rom(r['n'])}"
    pimg=TC['hero'] if plac=='tc' else b64(rows[0]['thumb'],(440,248)) if plac=='ep1' else b64(plac,(440,248)) if plac else None
    th=[b64(r['thumb'],(64,36)) if r['thumb'] else None for r in rows]
    D=[[r['n'],r['g'],r['lab'],r['title'],r['min'],r['gap'],r['pics'],r['sfxh'],r['seams'],r['s']] for r in rows]
    works.append(dict(id=w,title=title,by=by,acc=acc,img=pimg,groups=groups,th=th,D=D))
json.dump(works,sys.stdout,ensure_ascii=False)

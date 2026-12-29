# builds a song's page folder: python3 make.py SONG_DIR SHARED_DIR(tray, kit)   (SONG_DIR/song.json must have title, desc, store)
import sys, json, shutil, html, os, re
d,sh=sys.argv[1:3]; here=os.path.dirname(os.path.abspath(__file__)); S=json.load(open(d+'/song.json'))
for k in ('title','desc','store','rev','bpm','chords','sections','roles','clips'): assert k in S,k
t=open(here+'/template.html').read(); t=t.replace('__ROBOTS__','').replace('__TITLE__',html.escape(S['title'])).replace('__DESC__',html.escape(S['desc'])).replace('__STORE__',re.sub(r'[^\w-]','',S['store']))
open(d+'/index.html','w').write(t)
for f in ('tray.json','tray.mp3','kit.json')+(('kit.mp3',) if S.get('sketch') else ()):
    if os.path.abspath(sh)!=os.path.abspath(d): shutil.copy(sh+'/'+f,d+'/'+f)
print(sorted(os.listdir(d)))

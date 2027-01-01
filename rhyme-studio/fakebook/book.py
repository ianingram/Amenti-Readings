# The songbook: writes every sheet and the contents page of rhyme-studio/ (GitHub Pages) from songs.json.
# python3 fakebook/book.py AUDIO_DIR STAGE_DIR     AUDIO_DIR/<song>/{band,voices}.mp3 as on the song's Claude page.
# Audio plays from the Media Door (names carry a content hash, since the door never overwrites); new files go to STAGE_DIR for to-door.yml.
# A song with no new recording needs no files: AUDIO_DIR may be empty. 'sheet' in songs.json = the kept take's folder; 'title' = its name in the book.
# Before running: save each song's database document song/placement as <song>/placement.json (nothing to save = no file).
import sys, json, html, os, hashlib, shutil, re
A,ST=sys.argv[1:3]; here=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(here); DOOR='https://amenti-media.ingram-ian.workers.dev/m/rhyme-studio/'; e=html.escape
K=json.load(open(R+'/songs.json')); T=open(here+'/template.html').read()
def door(f,d):
    h=hashlib.sha256(open(f,'rb').read()).hexdigest()[:8]; n=os.path.basename(f).replace('.mp3','-%s.mp3'%h); os.makedirs(ST+'/'+d,exist_ok=True); shutil.copy(f,ST+'/'+d+'/'+n); return DOOR+d+'/'+n
sh={n:door(here+'/shared/%s.mp3'%n,'shared') for n in ('tray','kit')}; rows=[]
for i,s in enumerate(K['songs'],1):
    sd=s['dir']+('/'+s['sheet'] if s.get('sheet') else ''); d=R+'/'+sd; S=json.load(open(d+'/song.json')); S['edit']=s['edit']; S.pop('mp3',None)
    if s.get('mp3'): S['mp3']=s['mp3']
    was=S.get('audio') or {}; S['audio']=dict(sh); S['home']='../'*(sd.count('/')+1)
    if not S.get('sketch') or S.get('voiced'): S['audio'].update({n:door(f,s['dir']) if os.path.exists(f:='%s/%s/%s.mp3'%(A,s['dir'],n)) else was[n] for n in (('voices',) if S.get('sketch') else ('band','voices'))})   # no new recording: the one already on the door
    json.dump(S,open(d+'/song.json','w'),ensure_ascii=False)
    for f in ('tray.json','kit.json'): shutil.copy(here+'/shared/'+f,d+'/'+f)
    P=json.load(open(d+'/placement.json')) if os.path.exists(d+'/placement.json') else {}
    M=P.get('meta') or {}; title=s.get('title') or M.get('title') or S['title']; bpm=M.get('bpm') or S['bpm']; bars=len(S['chords'])+(M.get('bars') or 0); sec=round(bars*240/bpm)
    open(d+'/index.html','w').write(T.replace('__ROBOTS__','<meta name="robots" content="noindex">').replace('__TITLE__',e(title)).replace('__DESC__',e(S['desc'])).replace('__STORE__',re.sub(r'[^\w-]','',S['store'])))
    key=re.search(r'[A-G]b? (minor|major)',S.get('feel') or ''); facts=', '.join(x for x in (key and key[0],'%d beats a minute'%bpm,'%d bars'%bars,'%d:%02d'%divmod(sec,60)) if x)
    if s.get('hide'): continue          # unfinished: its sheet is kept, but not listed
    rows.append(f'''<li><a class="t" href="{sd}/"><span class="n">{len(rows)+1}</span><span class="b"><strong>{e(title)}</strong><em>{e(s['where'])}</em><span class="f">{e(facts)}</span></span></a><span class="s">{e(s['state'])}{' <a href="%s" target="_blank" rel="noopener">Download the mp3</a>'%e(s['mp3']) if s.get('mp3') else ''}</span></li>''')
open(R+'/index.html','w').write('''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>'''+e(K['title'])+'''</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Kalam:wght@400;700&family=Noto+Music&display=swap">
<style>:root{--bg:#fff;--ink:#16130f;--soft:#5f574c;--line:#8f8376;--r:#a5182c}@media(prefers-color-scheme:dark){:root{--bg:#17140f;--ink:#f3ece0;--soft:#b9ad9b;--line:#7b7064;--r:#ff97a3}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:20px/1.4 Kalam,"Comic Sans MS",cursive}header,ol,footer{max-width:940px;margin:0 auto;padding:0 24px}
h1{font-size:clamp(38px,7vw,64px);line-height:1.1;margin:44px 0 0}header p{margin:6px 0 30px;color:var(--soft)}
ol{list-style:none}li{border-top:1px solid var(--line);padding:18px 0 20px;display:flex;flex-wrap:wrap;gap:4px 24px;align-items:baseline}li:last-child{border-bottom:1px solid var(--line)}
.t{flex:1 1 460px;display:flex;gap:20px;color:inherit;text-decoration:none}.n{font-size:34px;line-height:1.15;color:var(--soft);min-width:30px}.b{display:flex;flex-direction:column}strong{font-size:34px;line-height:1.15}em{font-style:normal}.f{color:var(--soft);font-size:17px}
.t:hover strong{color:var(--r)}a:focus-visible{outline:3px solid var(--r);outline-offset:4px}.s{color:var(--soft)}header a.vids{color:var(--r)}.s a{color:var(--r);display:block}footer{padding-top:24px;padding-bottom:60px;color:var(--soft);font-size:17px}</style></head><body>
<header><h1>'''+e(K['title'])+'''</h1><p>Words by Ian Ingram, '''+e(K['band'])+''' · <a class="vids" href="videos/">▶ Watch the videos</a></p></header>
<main><ol>'''+''.join(rows)+'''</ol></main><footer>Open a song to play it, follow the words on the beat, or print its sheet.</footer></body></html>''')
print(len(K['songs']),'sheets,',len(rows),'listed'); os.system('find %s -type f | xargs ls -la'%ST)

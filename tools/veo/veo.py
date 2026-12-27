# Amenti Studios · moving pictures with Veo (27 Dec 2026). Each clip: a painting already on the Media Door as the
# start frame plus a motion prompt, sent through amenti-proxy's /storyboard/video (Veo on Vertex, render key only),
# polled until done, saved as <tag>.mp4. Ian: "the animation scenes don't need Midjourney".
# sheet: {"book": ..., "model"?: ..., "negative"?: ..., "clips": [{"tag", "image": url, "prompt", "seconds"?, "model"?}]}
# usage: python3 veo.py <sheet.json> <outdir>
import sys, os, json, time, base64, urllib.request
W = 'https://amenti-proxy.ingram-ian.workers.dev'
KEY = os.environ.get('VOICE_RENDER_KEY', '')
sheet = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
def post(path, body):
    rq = urllib.request.Request(W + path, data=json.dumps(body).encode(), method='POST',
         headers={'Content-Type': 'application/json', 'Origin': 'https://ianingram.github.io', 'x-amenti-render': KEY, 'User-Agent': 'curl/8.5 (amenti-veo)'})
    try:
        with urllib.request.urlopen(rq, timeout=300) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e: return {'error': 'http_%d' % e.code, 'detail': e.read().decode()[:600]}
log = []
for c in sheet['clips']:
    models = [c.get('model') or sheet.get('model') or 'veo-3.1-lite-generate-001'] + list(sheet.get('fallback', []))   # no silent fallback to a dearer model
    done = False
    for model in dict.fromkeys(models):
        st = post('/storyboard/video', {'model': model, 'prompt': c['prompt'], 'image': c['image'], 'aspect': '16:9',
                  'seconds': c.get('seconds', 8), 'negative': c.get('negative', sheet.get('negative', '')), 'audio': False})
        print(c['tag'], model, 'start', {k: v for k, v in st.items() if k != 'detail'}, (st.get('detail') or '')[:300], flush=True)
        if 'op' not in st: continue
        t0 = time.time()
        while time.time() - t0 < 900:
            time.sleep(15); p = post('/storyboard/video/poll', {'model': model, 'op': st['op']})
            if p.get('error'): print(' poll', p, flush=True); continue
            if p.get('done'):
                for k, v in enumerate(p.get('videos') or []):
                    fn = os.path.join(out, '%s-%d.mp4' % (c['tag'], k)); open(fn, 'wb').write(base64.b64decode(v)); print(' saved', fn, flush=True); done = True
                if not done: print(' done without video:', p.get('detail'), flush=True)
                break
        if done: log.append({'tag': c['tag'], 'model': model, 'secs': round(time.time() - t0)}); break
    if not done: log.append({'tag': c['tag'], 'failed': True})
json.dump(log, open(os.path.join(out, 'log.json'), 'w'), indent=1); print(log)
if not any(not x.get('failed') for x in log): sys.exit(1)

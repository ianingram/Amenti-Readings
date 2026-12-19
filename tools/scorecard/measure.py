"""Measure every Amenti Studios production from its files -> JSON for the scorecard.
python3 tools/scorecard/measure.py <readings-root> <seams.json> > scores.json
Targets for 10: voices = every speaker cast; seams = 10 - 2 per split sentence;
soundstage = share of time under a room; sfx = 12 per hour; score = a theme in the chapter;
pictures = no stretch over 3 min (-1 per extra minute); openers = first picture by cue 4."""
import json, glob, os, re, sys
R, SEAMS = sys.argv[1], json.load(open(sys.argv[2]))
WPS = 2.5
def words(t): return len(re.findall(r"\S+", t or ""))
def nsfx(x):
    if not x: return 0
    return len(x) if isinstance(x, list) else 1
out = {}
for w in sorted(os.listdir(R)):
    if not os.path.exists(f"{R}/{w}/ep01.json"): continue
    snd = json.load(open(f"{R}/{w}/sound.json"))
    chs = {c["n"]: c for c in snd.get("chapters") or [] if isinstance(c, dict) and "n" in c}
    art = json.load(open(f"{R}/{w}/art.json")) if os.path.exists(f"{R}/{w}/art.json") else None
    rows = []
    for f in sorted(glob.glob(f"{R}/{w}/ep*.json")):
        e = json.load(open(f)); n = int(re.findall(r"\d+", os.path.basename(f))[0]); cues = e["cues"]
        ch = chs.get(n, {}); t = 0; start = {}; dur = {}
        for q in cues:
            start[q["n"]] = t; dur[q["n"]] = words(q.get("text")) / WPS; t += dur[q["n"]]
        T = max(t, 1)
        # voices
        sp = [q for q in cues if q.get("role") not in (None, "Narrator", "Stage directions")]
        voices = 10 if not sp else round(10 * sum(1 for q in sp if q.get("cast")) / len(sp), 1)
        # seams
        ns = len(SEAMS.get(w, {}).get(str(n), []))
        seams = max(0, 10 - 2 * ns)
        # soundstage
        bed = ch.get("bed"); under = 0
        for q in cues:
            if "bed" in q: bed = q["bed"]
            if bed: under += dur[q["n"]]
        stage = round(10 * under / T, 1)
        # sfx and score
        fx = sum(nsfx(q.get("sfx")) + nsfx(q.get("under")) for q in cues) + nsfx(ch.get("sfx"))
        fx += int(ch.get("baked_fx") or 0)  # effects baked into recorded narration, counted in sound.json
        fxh = fx / (T / 3600)
        sfx = round(min(10, 10 * fxh / 12), 1)
        score = 10 if (ch.get("score") or any(q.get("score") for q in cues)) else 0
        # pictures
        pics = gap = pict = opener = thumb = None
        ents = (art or {}).get("episodes", {}).get(str(n)) or (art or {}).get("episodes", {}).get(n) or []
        if ents:
            pos = []
            for a in ents:
                c = next((q for q in cues if q["n"] == a["from"]), None); p = start.get(a["from"], 0)
                if c and a.get("at") and a["at"] in (c.get("text") or ""):
                    p += words(c["text"].split(a["at"])[0]) / WPS
                pos.append(p)
            pos.sort(); pts = [0] + pos + [T]
            gap = round(max(b - a for a, b in zip(pts, pts[1:])) / 60, 1)
            pics = len({i for a in ents for i in (a.get("images") or [])})
            pict = round(max(0, min(10, 10 - max(0, gap - 3))), 1)
            first = min(ents, key=lambda a: (a["from"], 1 if a.get("at") else 0))
            opener = 10 if first["from"] <= 4 else 0
            im = (first.get("images") or [None])[0]
            thumb = im if not im or im.startswith("http") else art.get("base", "") + im
        if ch.get("recorded"):  # whole scene mixed with its own sound and score
            ns, seams, stage, sfx, score = 0, 10, 10, 10, 10
        rows.append(dict(n=n, book=e.get("book"), title=e.get("title") or "", min=round(T / 60, 1),
            gap=gap, pics=pics, sfxh=round(fxh, 1), seams=ns, thumb=thumb,
            s=[voices, seams, stage, sfx, score, pict, opener]))
    out[w] = rows
json.dump(out, sys.stdout, ensure_ascii=False)

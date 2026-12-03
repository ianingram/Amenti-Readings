/* ==== FRUTON, THE SHIP'S SPARKLING FRUIT DRINK (2 Dec 2026): its soda machines, one copy in each page that has them
   (drum, hangar, engine-shop, briefing, cockpit). Keep the copies the same.
   FRUTON.machine(kind)  a machine 1.05 m wide, 2.0 m high, 0.82 m deep; its back on the wall at the group's origin,
                         its face to +z. kind: orange, kiwi, melon, mango, blackberry, cucumber-lemonade. The big lit
                         picture is the painting studio/fruton-<kind>.jpg with the name and ALL NATURAL over it (a
                         canvas glass of it until the painting loads); the selection column; the can tray; a pool of
                         its colour on the deck.
   FRUTON.bin()          a chrome bin for the empties, standing on the origin.                                      */
const FRUTON = (() => {
  const BASE = 'https://ianingram.github.io/moon-racer/';
  const tex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  /* shell, ink (the lettering's outline and the head), tag, sunburst, drink, fruit (skin, flesh), name gradient, straw, the light on the deck */
  const K = {
    orange:              { shell: 0xe0621c, ink: '#6b2200', tag: 'SPARKLING ORANGE',     sun: ['#fff1b8', '#ffa22e', '#c2410c'], liq: ['#ffd66b', '#ff9a1a', '#e05a00'], fruit: ['#ff9a1f', '#ffd27a'], name: ['#ffe27a', '#ff8a00'], straw: '#e8332a', pool: 0xffa040, col: '#ff9a1a', label: 'ORANGE' },
    kiwi:                { shell: 0x3f8a2a, ink: '#1f4a12', tag: 'SPARKLING KIWI',       sun: ['#f3ffb8', '#8fd14f', '#2f6e1e'], liq: ['#e8fb8a', '#7cc63a', '#4b8f22'], fruit: ['#7e5a2c', '#9fd23e'], name: ['#dfff7a', '#5fae2a'], straw: '#3f8f2a', pool: 0x9cff6a, col: '#7cc63a', label: 'KIWI' },
    melon:               { shell: 0x5fae84, ink: '#174a32', tag: 'SPARKLING MELON',      sun: ['#f2fff0', '#a6e6b6', '#3a8f64'], liq: ['#eaffd6', '#b6ea98', '#78bc6c'], fruit: ['#c9e58c', '#ffb36a'], name: ['#e8ffd0', '#45a874'], straw: '#ff8a50', pool: 0xa8ffc8, col: '#b6ea98', label: 'MELON' },
    mango:               { shell: 0xf0a020, ink: '#7a3a00', tag: 'SPARKLING MANGO',      sun: ['#fff6c0', '#ffc22e', '#e0700c'], liq: ['#ffe07a', '#ffb020', '#e87a00'], fruit: ['#ffb52e', '#ffd04a'], name: ['#fff07a', '#ff9a00'], straw: '#e8332a', pool: 0xffc040, col: '#ffc22e', label: 'MANGO' },
    blackberry:          { shell: 0x4a1a5c, ink: '#2a0a35', tag: 'SPARKLING BLACKBERRY', sun: ['#f0dcff', '#9a5ac8', '#3a0f55'], liq: ['#c84a8e', '#6a1a5a', '#2a0830'], fruit: ['#2a0c34', '#8a1a4a'], name: ['#f4d2ff', '#8a3ab8'], straw: '#8a2aa8', pool: 0xc070ff, col: '#9a2a7a', label: 'BLACKBERRY' },
    'cucumber-lemonade': { shell: 0xb6d24a, ink: '#38560e', tag: 'CUCUMBER LEMONADE',    sun: ['#fffbd2', '#e6f07a', '#5aa040'], liq: ['#fbffd6', '#e8f59a', '#bcd870'], fruit: ['#ffe23a', '#5a9a34'], name: ['#fff7a0', '#7ab83a'], straw: '#ffcf2a', pool: 0xe8ff80, col: '#dff07a', label: 'CUCUMBER\nLEMONADE' } };
  const KINDS = Object.keys(K);
  /* fit text to a width */
  const fit = (x, t, max, px, font) => { let s = px; do { x.font = font.replace('#', s); s -= 1; } while (x.measureText(t).width > max && s > 10); };
  /* the lettering over the picture: the name in fat round letters, the flavour, an ALL NATURAL seal and line */
  function over(x, w, h, k) {
    x.save(); x.translate(w / 2, 150); x.rotate(-.06); x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = 'italic 900 170px "Arial Rounded MT Bold", "Arial Black", Helvetica, sans-serif'; x.lineJoin = 'round';
    x.lineWidth = 26; x.strokeStyle = k.ink; x.strokeText('Fruton', 0, 0); x.lineWidth = 10; x.strokeStyle = '#ffffff'; x.strokeText('Fruton', 0, 0);
    const lg = x.createLinearGradient(0, -80, 0, 80); lg.addColorStop(0, '#ffffff'); lg.addColorStop(.5, k.name[0]); lg.addColorStop(1, k.name[1]); x.fillStyle = lg; x.fillText('Fruton', 0, 0); x.restore();
    x.fillStyle = k.ink; x.beginPath(); x.roundRect(w / 2 - 210, 238, 420, 50, 25); x.fill(); x.fillStyle = '#ffffff'; x.textAlign = 'center'; x.textBaseline = 'middle'; fit(x, k.tag, 384, 30, 'bold #px Helvetica, Arial, sans-serif'); x.fillText(k.tag, w / 2, 264);
    x.save(); x.translate(w - 108, 392); x.rotate(.18); x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = 16; x.fillStyle = '#d4af50'; x.beginPath(); for (let i = 0; i < 40; i++) { const r = i % 2 ? 80 : 88, a = i / 40 * Math.PI * 2; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.closePath(); x.fill(); x.shadowColor = 'transparent';
    x.fillStyle = '#fff6d8'; x.beginPath(); x.arc(0, 0, 70, 0, 6.3); x.fill(); x.strokeStyle = '#b8862e'; x.lineWidth = 3; x.beginPath(); x.arc(0, 0, 62, 0, 6.3); x.stroke();
    x.fillStyle = '#2f6e1e'; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(s * 16, -38, 14, 6, s * .6, 0, 6.3); x.fill(); }
    x.fillStyle = k.ink; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = 'bold 34px Helvetica, Arial, sans-serif'; x.fillText('ALL', 0, -6); x.font = 'bold 22px Helvetica, Arial, sans-serif'; x.fillText('NATURAL', 0, 22); x.restore();
    x.fillStyle = 'rgba(0,0,0,.35)'; x.fillRect(0, h - 66, w, 66); x.fillStyle = '#ffffff'; x.font = 'italic bold 30px Helvetica, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('ALL NATURAL · ice cold · all the fizz', w / 2, h - 33); }
  /* the canvas picture, until the painting loads: a sunburst, a tall glass of it fizzing, its fruit at the foot */
  function art(kind) { const k = K[kind];
    return tex(640, 1280, (x, w, h) => { const R = (a, b) => a + Math.random() * (b - a);
      const bg = x.createRadialGradient(w / 2, h * .46, 20, w / 2, h * .5, h * .75); bg.addColorStop(0, k.sun[0]); bg.addColorStop(.45, k.sun[1]); bg.addColorStop(1, k.sun[2]); x.fillStyle = bg; x.fillRect(0, 0, w, h);
      x.save(); x.translate(w / 2, h * .46); for (let i = 0; i < 28; i++) { x.rotate(Math.PI * 2 / 28); x.fillStyle = i % 2 ? 'rgba(255,255,230,.14)' : 'rgba(0,0,0,0)'; x.beginPath(); x.moveTo(0, 0); x.lineTo(-60, -h); x.lineTo(60, -h); x.fill(); } x.restore();
      const gx = w / 2, gt = h * .27, gb = h * .74, tw = 150, bw = 120, lt = gt + 70;
      const glass = () => { x.beginPath(); x.moveTo(gx - tw, gt); x.lineTo(gx + tw, gt); x.lineTo(gx + bw, gb); x.quadraticCurveTo(gx + bw, gb + 22, gx + bw - 20, gb + 22); x.lineTo(gx - bw + 20, gb + 22); x.quadraticCurveTo(gx - bw, gb + 22, gx - bw, gb); x.closePath(); };
      x.save(); x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 40; x.shadowOffsetY = 18; glass(); x.fillStyle = 'rgba(255,255,255,.12)'; x.fill(); x.restore();
      x.save(); glass(); x.clip();
      const lq = x.createLinearGradient(gx - tw, 0, gx + tw, 0); lq.addColorStop(0, k.liq[2]); lq.addColorStop(.35, k.liq[1]); lq.addColorStop(.6, k.liq[0]); lq.addColorStop(1, k.liq[2]); x.fillStyle = lq; x.fillRect(0, lt, w, h);
      x.save(); x.translate(gx + 40, lt); x.rotate(.22); for (let i = -14; i < 30; i++) { x.fillStyle = i % 2 ? '#ffffff' : k.straw; x.fillRect(-11, -260 + i * 22, 22, 22); } x.restore();
      for (const [ix, iy, s, r] of [[-70, 70, 78, -.3], [45, 105, 70, .4], [-20, 190, 66, .15], [70, 250, 58, -.5]]) { x.save(); x.translate(gx + ix, lt + iy); x.rotate(r); x.fillStyle = 'rgba(255,255,255,.28)'; x.strokeStyle = 'rgba(255,255,255,.75)'; x.lineWidth = 3; x.beginPath(); x.roundRect(-s / 2, -s / 2, s, s, 12); x.fill(); x.stroke(); x.restore(); }
      for (let i = 0; i < 320; i++) { const by = R(lt + 6, gb + 10), bx = gx + R(-bw - 25, bw + 25), r = R(1.5, 3.5) + 5 * Math.pow((gb - by) / (gb - lt), 2) * Math.random(); x.strokeStyle = 'rgba(255,255,255,.8)'; x.lineWidth = 1.4; x.beginPath(); x.arc(bx, by, r, 0, 6.3); x.stroke(); }
      const sh = x.createLinearGradient(gx - tw, 0, gx + tw, 0); sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(.12, 'rgba(255,255,255,.45)'); sh.addColorStop(.2, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = sh; x.fillRect(0, gt, w, h); x.restore();
      x.fillStyle = 'rgba(255,255,255,.92)'; for (let i = 0; i < 26; i++) { x.beginPath(); x.arc(gx - tw + 18 + i * (2 * tw - 36) / 25, lt + R(-6, 4), R(12, 22), 0, 6.3); x.fill(); }
      x.strokeStyle = 'rgba(255,255,255,.7)'; x.lineWidth = 4; glass(); x.stroke();
      /* the fruit: round ones for most, a heap of berries for the blackberry, lemons and cucumber slices for the lemonade */
      const ball = (cx, cy, r, c0, c1) => { const g = x.createRadialGradient(cx - r * .35, cy - r * .4, r * .1, cx, cy, r); g.addColorStop(0, '#ffffff'); g.addColorStop(.25, c0); g.addColorStop(1, c1);
        x.save(); x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 22; x.shadowOffsetY = 10; x.fillStyle = g; x.beginPath(); x.arc(cx, cy, r, 0, 6.3); x.fill(); x.restore(); };
      const half = (cx, cy, r, skin, flesh) => { x.save(); x.translate(cx, cy); x.scale(1, .6); x.fillStyle = skin; x.beginPath(); x.arc(0, 0, r, 0, 6.3); x.fill(); x.fillStyle = flesh; x.beginPath(); x.arc(0, 0, r * .88, 0, 6.3); x.fill(); x.fillStyle = 'rgba(255,255,255,.35)'; x.beginPath(); x.arc(0, 0, r * .25, 0, 6.3); x.fill(); x.restore(); };
      if (kind === 'blackberry') { for (const [cx, cy, s] of [[150, h * .85, 1], [330, h * .88, 1.2], [510, h * .85, 1], [560, h * .76, .7]]) for (let i = 0; i < 26; i++) { const a = R(0, 6.3), d = Math.sqrt(Math.random()) * 55 * s; ball(cx + Math.cos(a) * d, cy + Math.sin(a) * d * .7, 13 * s, k.fruit[1], k.fruit[0]); } }
      else if (kind === 'cucumber-lemonade') { ball(150, h * .84, 100, k.fruit[0], '#c9a400'); half(330, h * .875, 100, '#e8c400', '#fff6a8'); half(520, h * .86, 80, '#3f7a24', '#dff2b0'); half(560, h * .77, 56, '#3f7a24', '#dff2b0'); }
      else { const skin = kind === 'melon' ? '#c9e58c' : k.fruit[0], dark = kind === 'kiwi' ? '#4a3216' : kind === 'mango' ? '#d8402a' : kind === 'melon' ? '#8fb05a' : '#c95300';
        ball(150, h * .84, 110, skin, dark); ball(510, h * .855, 100, skin, dark); half(330, h * .875, 105, dark, k.fruit[1]); half(560, h * .76, 60, dark, k.fruit[1]); }
      for (let i = 0; i < 26; i++) { const a = R(-Math.PI, 0), d = R(170, 260); x.fillStyle = k.liq[1]; x.globalAlpha = R(.6, .95); x.beginPath(); x.ellipse(gx + Math.cos(a) * d * 1.2, lt + Math.sin(a) * d * .6 + 40, R(4, 10), R(6, 14), a, 0, 6.3); x.fill(); } x.globalAlpha = 1;
      over(x, w, h, k); }); }
  /* the painting, when it is in the repo, takes the canvas glass's place under the lettering */
  function paint(t, kind) { const img = new Image(); img.crossOrigin = 'anonymous'; let tried = 0;
    img.onload = () => { const c = t.image, x = c.getContext('2d'), w = c.width, h = c.height, s = Math.max(w / img.width, h / img.height); x.drawImage(img, (w - img.width * s) / 2, (h - img.height * s) / 2, img.width * s, img.height * s); over(x, w, h, K[kind]); t.needsUpdate = true; };
    img.onerror = () => { if (!tried++) img.src = BASE + 'studio/fruton-' + kind + '.jpg'; }; img.src = 'studio/fruton-' + kind + '.jpg'; }
  /* the selection column: all six, this machine's own first */
  function column(kind) {
    return tex(256, 1024, (x, w, h) => { x.fillStyle = '#16181c'; x.fillRect(0, 0, w, h);
      x.fillStyle = '#062a12'; x.fillRect(24, 40, w - 48, 90); x.fillStyle = '#7dff9a'; x.font = 'bold 26px Menlo, monospace'; x.textAlign = 'center'; x.fillText('FRUTON', w / 2, 78); x.font = '20px Menlo, monospace'; x.fillText('2 CR · COLD', w / 2, 110);
      [kind, ...KINDS.filter(n => n !== kind)].forEach((n, i) => { const y = 170 + i * 96, k = K[n]; x.fillStyle = '#2a2e35'; x.beginPath(); x.roundRect(24, y, w - 48, 80, 10); x.fill();
        x.fillStyle = k.col; x.beginPath(); x.roundRect(40, y + 12, 34, 56, 6); x.fill(); x.fillStyle = 'rgba(255,255,255,.5)'; x.fillRect(44, y + 16, 6, 48); x.fillStyle = '#d8d8d8'; x.fillRect(40, y + 12, 34, 6);
        x.fillStyle = '#f2efe6'; x.textAlign = 'left'; x.textBaseline = 'alphabetic'; const ln = k.label.split('\n');
        if (ln.length > 1) { fit(x, ln[0], 110, 18, 'bold #px Helvetica, Arial, sans-serif'); x.fillText(ln[0], 84, y + 36); x.fillText(ln[1], 84, y + 60); }
        else { fit(x, ln[0], 110, 22, 'bold #px Helvetica, Arial, sans-serif'); x.fillText(ln[0], 84, y + 48); }
        x.fillStyle = '#ffd070'; x.beginPath(); x.arc(w - 40, y + 40, 9, 0, 6.3); x.fill(); });
      x.fillStyle = '#9aa0a8'; x.fillRect(w / 2 - 50, 770, 100, 70); x.fillStyle = '#16181c'; x.fillRect(w / 2 - 6, 782, 12, 46);
      x.fillStyle = '#2a2e35'; x.fillRect(30, 870, w - 60, 110); x.fillStyle = '#7fe6ff'; x.font = '18px Menlo, monospace'; x.textAlign = 'center'; x.fillText('TAP CARD', w / 2, 930); }); }
  const chrome = new THREE.MeshStandardMaterial({ color: 0xd8dde2, metalness: 1, roughness: .18 }), black = new THREE.MeshStandardMaterial({ color: 0x0d0f12, metalness: .4, roughness: .5 });
  function machine(kind) { const k = K[kind] || K.orange, g = new THREE.Group(), W = 1.05, H = 1.95, D = .82;
    const body = new THREE.Mesh(new THREE.BoxGeometry(W, H, D), new THREE.MeshStandardMaterial({ color: k.shell, metalness: .35, roughness: .32 })); body.position.set(0, H / 2 + .06, D / 2); g.add(body);
    const plinth = new THREE.Mesh(new THREE.BoxGeometry(W - .06, .08, D - .06), black); plinth.position.set(0, .04, D / 2); g.add(plinth);
    const a = art(kind); paint(a, kind); const pic = new THREE.Mesh(new THREE.PlaneGeometry(.66, 1.32), new THREE.MeshBasicMaterial({ map: a, toneMapped: false, color: new THREE.Color(1.08, 1.08, 1.08) })); pic.position.set(-.15, 1.13, D + .012); g.add(pic);
    for (const [x, y, w, h] of [[-.15, 1.81, .72, .035], [-.15, .45, .72, .035], [-.505, 1.13, .035, 1.4], [.205, 1.13, .035, 1.4]]) { const f = new THREE.Mesh(new THREE.BoxGeometry(w, h, .03), chrome); f.position.set(x, y, D + .015); g.add(f); }
    const col = new THREE.Mesh(new THREE.PlaneGeometry(.24, .96), new THREE.MeshBasicMaterial({ map: column(kind), toneMapped: false })); col.position.set(.355, 1.25, D + .012); g.add(col);
    const tray = new THREE.Mesh(new THREE.BoxGeometry(.62, .2, .06), black); tray.position.set(-.1, .26, D + .01); g.add(tray);
    const flap = new THREE.Mesh(new THREE.BoxGeometry(.56, .15, .02), new THREE.MeshStandardMaterial({ color: 0x2a2e35, metalness: .6, roughness: .3, transparent: true, opacity: .85 })); flap.position.set(-.1, .26, D + .045); flap.rotation.x = -.15; g.add(flap);
    const head = new THREE.Mesh(new THREE.PlaneGeometry(W - .06, .16), new THREE.MeshBasicMaterial({ toneMapped: false, map: tex(512, 80, (x, w, h) => { x.fillStyle = k.ink; x.fillRect(0, 0, w, h);
      x.fillStyle = '#ffffff'; x.font = 'italic 900 58px "Arial Black", Helvetica, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('Fruton', w / 2, h / 2 + 2); }) })); head.position.set(0, H - .04, D + .012); g.add(head);
    const pool = new THREE.Mesh(new THREE.CircleGeometry(1.1, 32), new THREE.MeshBasicMaterial({ color: k.pool, transparent: true, opacity: .16, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
    pool.rotation.x = -Math.PI / 2; pool.scale.y = .7; pool.position.set(-.1, .02, D + .55); g.add(pool);
    g.userData.fruton = kind; return g; }
  function bin() { const g = new THREE.Group(), b = new THREE.Mesh(new THREE.CylinderGeometry(.2, .18, .7, 20), chrome); b.position.y = .35; g.add(b);
    const lid = new THREE.Mesh(new THREE.TorusGeometry(.17, .03, 8, 24), new THREE.MeshStandardMaterial({ color: 0x2a6a3a, metalness: .4, roughness: .4 })); lid.rotation.x = Math.PI / 2; lid.position.y = .71; g.add(lid); return g; }
  return { machine, bin, KINDS, W: 1.05, D: .82 };
})();

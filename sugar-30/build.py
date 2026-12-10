"""Generates index.html + compositions for 'What happens if you quit sugar for 30 days?'.
16 shots: a 3D set piece per shot (compositions/world.html, Three.js) under a 2D SVG shot (rig.py). Re-run: python3 build.py"""
import math, os
from rig import W, H, Scene, PROPS, joint

TOTAL = 35.0
VO = [0.1, 3.8, 10.35, 15.05, 19.3, 24.55, 30.7]
VO_LEN = [3.59, 6.43, 4.57, 4.14, 5.12, 6.0, 3.5]
CUTS = [0, 1.6, 3.8, 5.1, 6.7, 8.2, 10.35, 12.9, 15.05, 17.2, 19.3, 21.2, 24.55, 27.1, 28.75, 30.7, TOTAL]
CAPS = [(0, 1.33, 'WHAT HAPPENS TO YOUR BODY'), (1.6, 2.6, 'IF YOU QUIT SUGAR'), (2.6, 3.65, 'FOR <b>30 DAYS?</b>'),
        (3.8, 4.85, '<b>DAYS 1–3:</b>'), (5.1, 6.35, 'THE CRAVINGS HIT <b>HARD.</b>'), (6.72, 7.3, 'HEADACHES,'), (7.45, 8.2, 'BAD MOODS,'),
        (8.27, 9.15, 'AND EVERY <b>DONUT</b>'), (9.15, 10.2, 'IS CALLING YOUR NAME.'),
        (10.35, 11.05, '<b>DAY 7:</b>'), (11.22, 12.6, 'YOUR TASTE BUDS <b>RESET.</b>'), (12.95, 13.9, 'FRUIT SUDDENLY TASTES'), (13.9, 14.9, 'WAY <b>SWEETER.</b>'),
        (15.05, 15.8, '<b>WEEK 2:</b>'), (15.8, 16.3, 'NO MORE'), (16.3, 17.2, 'SUGAR <b>CRASHES.</b>'), (17.22, 18.3, 'YOUR ENERGY STAYS'), (18.3, 19.15, '<b>STEADY</b> ALL DAY.'),
        (19.3, 20.0, '<b>WEEK 3:</b>'), (20.0, 20.85, 'YOUR TEETH <b>WIN.</b>'), (21.2, 21.9, 'THE BACTERIA'), (21.9, 22.9, 'THAT CAUSE CAVITIES'),
        (22.9, 23.4, 'LOSE THEIR'), (23.4, 24.4, '<b>FAVORITE FOOD.</b>'),
        (24.55, 25.25, '<b>DAY 30:</b>'), (25.48, 26.25, 'IF YOU ATE A LOT'), (26.25, 27.05, 'OF SUGAR BEFORE,'), (27.29, 27.9, 'YOU MAY LOSE'),
        (27.9, 28.6, '<b>BELLY FAT,</b>'), (28.85, 29.6, 'AND EVEN FAT'), (29.6, 30.55, 'AROUND YOUR <b>LIVER.</b>'),
        (30.7, 31.5, 'COULD YOU LAST'), (31.5, 32.5, '<b>30 DAYS?</b>'), (32.7, 33.4, 'COMMENT THE DAY'), (33.4, TOTAL - .05, "YOU'D <b>GIVE UP.</b>")]

PROPS['donut'] = ('<circle r="46" fill="#d9954a"/><circle r="41" fill="#ff7fb0"/><circle r="15" fill="#d9954a"/><circle r="11" fill="#8a5a2c"/>'
                  + ''.join(f'<rect x="{x}" y="{y}" width="12" height="4" rx="2" fill="{c}" transform="rotate({r} {x} {y})"/>'
                            for x, y, r, c in [(-30, -10, 30, '#fff'), (14, -30, -20, '#7fd6ff'), (22, 14, 60, '#f2c94c'), (-14, 24, -40, '#7bd35a'), (-8, -34, 10, '#f2c94c'), (26, -6, 80, '#fff')]))
PROPS['berry'] = ('<path d="M-30 -16 Q0 -30 30 -16 Q34 22 0 50 Q-34 22 -30 -16 Z" fill="#e8324a"/>'
                  + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="2.5" ry="4" fill="#ffe08a"/>' for x, y in [(-14, 0), (10, -4), (0, 16), (-8, 30), (14, 22), (20, 4)])
                  + '<path d="M-24 -20 L-8 -12 L0 -30 L8 -12 L24 -20 L12 -6 L-12 -6 Z" fill="#3aa04a"/>')

# ---------------------------------------------------------------- 3D world: one set piece and one camera move per shot
SHOTS = [  # set, camera from, camera to, look-at, roll from, roll to
    ('cubes', (0, 0, 14), (0, 0, 7.5), (0, 0, 0), -.06, .06),
    ('cubes', (8, 2, 10), (-6, 3, 10), (0, 0, 0), 0, 0),
    ('storm', (0, 0, 9), (0, 0, 6.5), (0, 0, 0), .1, -.1),
    ('donuts', (0, 1, 11), (0, -1, 9), (0, 0, 0), 0, .1),
    ('storm', (3, 1, 8), (-3, -1, 7), (0, 0, 0), -.15, .15),
    ('donuts', (0, 0, 12), (2, 1, 10.5), (0, 0, 0), 0, 0),
    ('fruit', (0, 4, 12), (6, 2, 9), (0, 0, 0), 0, 0),
    ('fruit', (0, 0, 6.5), (0, 0, 4.8), (0, 0, 0), 0, .2),
    ('bolts', (0, 0, 10), (0, 0, 7), (0, 0, 0), 0, 0),
    ('bolts', (0, 0, 8), (0, 0, 2), (0, 0, -10), -.3, .3),
    ('tooth', (6, 2, 9), (-6, 2, 9), (0, 0, 0), 0, 0),
    ('tooth', (0, 1, 6.5), (0, 0, 5.5), (0, 0, 0), 0, .08),
    ('gold', (0, 2, 12), (0, 0, 9), (0, 0, 0), 0, 0),
    ('gold', (7, 1, 8), (4, 2, 9), (0, 0, 0), 0, 0),
    ('gold', (-5, 3, 9), (-2, 1, 8), (0, 0, 0), 0, 0),
    ('cubes', (0, 0, 10), (0, -2, 13), (0, 0, 0), 0, 0),
]
assert len(SHOTS) == len(CUTS) - 1
shots_js = ','.join(f'[{CUTS[i]},{CUTS[i + 1]},"{s}",{list(a)},{list(b)},{list(l)},{r0},{r1}]' for i, (s, a, b, l, r0, r1) in enumerate(SHOTS))
WORLD_JS = r'''
(function () {
  const W = 1080, H = 1920, SHOTS = [%SHOTS%];
  const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  function rng(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const ease = (x) => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);
  const std = (c, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: .55 }, o));
  function stage(bg) { const s = new THREE.Scene(); s.background = new THREE.Color(bg);
    s.add(new THREE.HemisphereLight(0xffffff, 0x886677, 1.6));
    const k = new THREE.DirectionalLight(0xfff2dd, 2.4); k.position.set(5, 8, 10); s.add(k);
    const r = new THREE.DirectionalLight(0xbfe0ff, 1.2); r.position.set(-8, 3, -6); s.add(r); return s; }
  const sets = {}, anim = {};

  // sugar cubes raining
  { const s = stage("#ffcfe0"), r = rng(1), geo = new THREE.BoxGeometry(1, 1, 1), mat = std("#ffffff", { roughness: .8 }), cubes = [];
    for (let i = 0; i < 70; i++) { const m = new THREE.Mesh(geo, mat); s.add(m);
      cubes.push({ m, x: (r() - .5) * 22, z: -22 + r() * 24, y0: r() * 30, v: 2.5 + r() * 2.5, rx: r() * 3, ry: r() * 3, sc: .5 + r() * .9 }); }
    sets.cubes = s; anim.cubes = (t) => { for (const c of cubes) { const y = 15 - ((c.y0 + t * c.v) % 30);
      c.m.position.set(c.x, y, c.z); c.m.rotation.set(c.rx + t * 1.3, c.ry + t, 0); c.m.scale.setScalar(c.sc); } }; }
  // stormy craving: one giant cube, lightning flicker
  { const s = stage("#3a0f2a"), cube = new THREE.Mesh(new THREE.BoxGeometry(3, 3, 3), std("#fff4f4", { roughness: .7 })); s.add(cube);
    const glow = new THREE.PointLight(0xff3355, 60, 30); glow.position.set(0, -3, 4); s.add(glow);
    const r = rng(2), bits = []; for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(.3, .3, .3), std("#ffd0e0")); s.add(m);
      bits.push({ m, a: r() * 6.28, d: 3 + r() * 5, y: (r() - .5) * 8, sp: .3 + r() }); }
    sets.storm = s; anim.storm = (t) => { cube.rotation.set(t * .7, t * .9, t * .3);
      const f = (t * 1.7) % 1; s.background.set(f < .05 || (f > .1 && f < .13) ? "#8a2a5a" : "#3a0f2a");
      for (const b of bits) { const a = b.a + t * b.sp; b.m.position.set(Math.cos(a) * b.d, b.y, Math.sin(a) * b.d); b.m.rotation.set(t, t * 2, 0); } }; }
  // donuts orbiting + one giant donut flying at the camera
  function donut(r) { const g = new THREE.Group();
    g.add(new THREE.Mesh(new THREE.TorusGeometry(1, .45, 20, 40), std("#d9954a")));
    const ice = new THREE.Mesh(new THREE.TorusGeometry(1, .47, 20, 40), std("#ff7fb0", { roughness: .35 })); ice.scale.set(1, 1, .6); ice.position.z = .14; g.add(ice);
    const cols = ["#ffffff", "#7fd6ff", "#f2c94c", "#7bd35a"];
    for (let i = 0; i < 26; i++) { const a = r() * 6.28, d = .75 + r() * .5, sp = new THREE.Mesh(new THREE.BoxGeometry(.18, .05, .05), std(cols[i % 4]));
      sp.position.set(Math.cos(a) * d, Math.sin(a) * d, .44); sp.rotation.z = r() * 3; g.add(sp); }
    return g; }
  { const s = stage("#ffe3a8"), r = rng(3), ds = [];
    for (let i = 0; i < 9; i++) { const d = donut(r); s.add(d); ds.push({ d, a: i / 9 * 6.28, y: (r() - .5) * 6, sp: r() * 2 }); }
    const big = donut(r); big.scale.setScalar(2.2); s.add(big);
    sets.donuts = s; anim.donuts = (t) => { for (const o of ds) { const a = o.a + t * .6; o.d.position.set(Math.cos(a) * 5.5, o.y + Math.sin(t * 2 + o.sp) * .4, Math.sin(a) * 5.5 - 2);
        o.d.rotation.set(.5 + t * .8, t * 1.2 + o.sp, 0); }
      const k = ease((t - 8.2) / 2.1); big.visible = t > 8.2; big.position.set(1.5, .8, -10 + 16 * k); big.rotation.set(.3 + t * .4, t * .8, 0); }; }
  // fruit carousel
  { const s = stage("#bff0c9"), r = rng(4), fr = [];
    const berry = () => { const g = new THREE.Group(), b = new THREE.Mesh(new THREE.SphereGeometry(.8, 20, 16), std("#e8324a", { roughness: .4 })); b.scale.set(1, 1.25, 1); g.add(b);
      const l = new THREE.Mesh(new THREE.ConeGeometry(.6, .4, 6), std("#3aa04a")); l.position.y = .95; l.rotation.x = Math.PI; g.add(l); return g; };
    const orange = () => new THREE.Mesh(new THREE.SphereGeometry(.85, 20, 16), std("#ff9a2a", { roughness: .7 }));
    const apple = () => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(.85, 20, 16), std("#d6303a", { roughness: .35 })));
      const st = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, .5), std("#6b4a2b")); st.position.y = .95; g.add(st); return g; };
    const makers = [berry, orange, apple];
    for (let i = 0; i < 12; i++) { const f = makers[i % 3](); s.add(f); fr.push({ f, a: i / 12 * 6.28, y: (r() - .5) * 5, ph: r() * 6 }); }
    sets.fruit = s; anim.fruit = (t) => { for (const o of fr) { const a = o.a + t * .5;
      o.f.position.set(Math.cos(a) * 4.2, o.y + Math.sin(t * 2.4 + o.ph) * .5, Math.sin(a) * 4.2 - 1); o.f.rotation.set(Math.sin(t + o.ph) * .4, t + o.ph, 0); } }; }
  // lightning bolts of energy
  { const s = stage("#26358f"), r = rng(5), sh = new THREE.Shape();
    [[0, 1.6], [.7, 1.6], [.25, .3], [.9, .3], [-.4, -1.8], [0, -.3], [-.6, -.3]].forEach(([x, y], i) => i ? sh.lineTo(x, y) : sh.moveTo(x, y));
    const geo = new THREE.ExtrudeGeometry(sh, { depth: .25, bevelEnabled: true, bevelSize: .05, bevelThickness: .05 }), mat = std("#ffd43b", { emissive: "#b88a00", emissiveIntensity: .5 }), bs = [];
    for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(geo, mat); s.add(m); bs.push({ m, x: (r() - .5) * 14, y: (r() - .5) * 18, z0: r() * 40, sp: 6 + r() * 6, ph: r() * 6 }); }
    sets.bolts = s; anim.bolts = (t) => { for (const b of bs) { b.m.position.set(b.x, b.y, -30 + ((b.z0 + t * b.sp) % 40)); b.m.rotation.set(0, t * 2 + b.ph, Math.sin(t + b.ph) * .4); } }; }
  // a shiny tooth with sparkles
  { const s = stage("#a8e6ff"), tooth = new THREE.Group(), white = std("#fbfbff", { roughness: .25 });
    const crown = new THREE.Mesh(new THREE.SphereGeometry(1.5, 32, 24), white); crown.scale.set(1.15, .85, 1); tooth.add(crown);
    for (const x of [-.6, .6]) { const root = new THREE.Mesh(new THREE.ConeGeometry(.55, 2.2, 20), white); root.position.set(x, -1.6, 0); root.rotation.x = Math.PI; root.rotation.z = x * .25; tooth.add(root); }
    for (const x of [-.55, .55]) { const bump = new THREE.Mesh(new THREE.SphereGeometry(.75, 20, 16), white); bump.position.set(x, .75, 0); tooth.add(bump); }
    s.add(tooth); const r = rng(6), sp = [];
    for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.OctahedronGeometry(.18), new THREE.MeshBasicMaterial({ color: "#ffffff" })); s.add(m); sp.push({ m, a: r() * 6.28, d: 2.4 + r() * 1.5, y: (r() - .5) * 4, ph: r() * 6 }); }
    sets.tooth = s; anim.tooth = (t) => { tooth.rotation.set(.15, t * .8, Math.sin(t) * .1); tooth.position.y = .4 + Math.sin(t * 1.6) * .2;
      for (const o of sp) { const a = o.a + t * .9; o.m.position.set(Math.cos(a) * o.d, o.y, Math.sin(a) * o.d); o.m.scale.setScalar(.6 + .6 * Math.abs(Math.sin(t * 3 + o.ph))); o.m.rotation.y = t * 3; } }; }
  // day 30 celebration: gold rings and confetti
  { const s = stage("#ffd9a0"), rings = [], conf = [], r = rng(7), cols = ["#ff7fb0", "#7fd6ff", "#7bd35a", "#ffffff", "#c0392b"];
    for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(new THREE.TorusGeometry(2.2 + i * 1.1, .14, 12, 80), std("#e8b030", { metalness: .7, roughness: .35 })); s.add(m); rings.push(m); }
    for (let i = 0; i < 90; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(.22, .12), new THREE.MeshBasicMaterial({ color: cols[i % 5], side: THREE.DoubleSide })); s.add(m);
      conf.push({ m, x: (r() - .5) * 16, z: (r() - .5) * 10, y0: r() * 20, v: 1.2 + r() * 1.5, ph: r() * 6 }); }
    sets.gold = s; anim.gold = (t) => { rings.forEach((m, i) => m.rotation.set(t * (.4 + i * .2), t * (.3 - i * .25), 0));
      for (const c of conf) { c.m.position.set(c.x + Math.sin(t * 2 + c.ph) * .3, 10 - ((c.y0 + t * c.v) % 20), c.z); c.m.rotation.set(t * 3 + c.ph, t * 2, 0); } }; }

  const cam = new THREE.PerspectiveCamera(50, W / H, .05, 300), V = (a) => new THREE.Vector3(a[0], a[1], a[2]);
  function renderAt(t) {
    const sh = SHOTS.find((s) => t < s[1]) || SHOTS[SHOTS.length - 1], k = ease((t - sh[0]) / (sh[1] - sh[0]));
    cam.position.copy(V(sh[3]).lerp(V(sh[4]), k)); cam.up.set(0, 1, 0); cam.lookAt(V(sh[5])); cam.rotateZ(sh[6] + (sh[7] - sh[6]) * k);
    anim[sh[2]](t); renderer.render(sets[sh[2]], cam);
  }
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  renderAt(0);
  const tl = gsap.timeline({ paused: true }); tl.set({}, {}, %TOTAL%); window.__timelines["world"] = tl;
})();
'''
world = f'''<template>
  <style> #root {{ position: absolute; inset: 0; background: #000; }} #gl {{ position: absolute; inset: 0; width: {W}px; height: {H}px; }} </style>
  <div id="root" data-composition-id="world" data-width="{W}" data-height="{H}"><canvas id="gl" width="{W}" height="{H}"></canvas></div>
  <script>{WORLD_JS.replace('%SHOTS%', shots_js).replace('%TOTAL%', str(TOTAL))}</script>
</template>
'''

# ---------------------------------------------------------------- 2D shots
BASE_CSS = '''
    .badge { position: absolute; left: 0; width: 1080px; top: 470px; text-align: center; font-size: 132px; color: #ffd43b; opacity: 0;
      -webkit-text-stroke: 16px #1a1420; paint-order: stroke fill; transform-origin: 50% 50%; }
    .card { position: absolute; background: #fffaf0; border-radius: 34px; box-shadow: 0 18px 0 rgba(26,20,32,.35); color: #1a1420; }'''
shots = []


def shot(i, zoom=1.07):
    sc = Scene(f's{i}', CUTS[i], CUTS[i + 1])
    sc.css = BASE_CSS
    sc.zoom = zoom
    shots.append(sc)
    return sc


def badge(sc, text, at):
    """A day label slams in, then shrinks up out of the way."""
    sc.html += f'    <div class="badge" id="{sc.id}-badge">{text}</div>\n'
    sc.raw(at, f'tl.fromTo("#{sc.id}-badge",{{opacity:0,scale:2.6,rotation:-12}},{{opacity:1,scale:1,rotation:-4,duration:.22,ease:"back.out(2.2)",immediateRender:false}},{at:.3f});'
               f'tl.to("#{sc.id}-badge",{{y:-150,scale:.55,duration:.35,ease:"power3.inOut"}},{at + .85:.3f});')


def hand_at(ch, side, at, dur, lx, ly, elbow=1, ease='power2.inOut'):
    ch.rl(side, at, dur, lx, ly, elbow, ease)
    return ch.x + lx * ch.sc, ch.y + ly * ch.sc


# 0: hook close-up, donut at her mouth
s = shot(0, 1.1)
m = s.char('maya', 540, 1930, 1.55, propR='donut')
m.rl('R', 0, .01, 175, -590, elbow=1)
m.rl('L', 0, .01, -120, -300, elbow=-1)
m.face(0, 'grin')
m.look(0, 10)
m.rl('R', .2, .4, 150, -600, elbow=1, ease='sine.inOut')
m.face(.75, 'o')
m.look(.75, 0)
m.tilt(.95, .25, -6)
m.blink(1.3)

# 1: wide, she throws the donut away; the 30-day challenge card pops
s = shot(1)
m = s.char('maya', 330, 1520, .82, propR='donut')
m.rl('R', 0, .01, 200, -620, elbow=1)
m.face(0, 'flat', brows=(14, -14, 0))
m.rl('R', s.t(2.0), .12, 150, -820, elbow=1, ease='power2.in')
hx, hy = hand_at(m, 'R', s.t(2.12), .2, 300, -560, elbow=1, ease='power3.out')
s.front += joint('s1-fly', 330 + 150 * .82, 1520 - 820 * .82, body=PROPS['donut'], extra=' opacity="0"')
s.O('#s1-maya-donut', s.t(2.12), .02, 1, 0)
s.O('#s1-fly', s.t(2.12), .02, 0, 1)
s.P('s1-fly', s.t(2.12), .6, dict(tx=1180, ty=-120, a=720, sx=1.4, sy=1.4), 'power1.out')
m.face(s.t(2.3), 'grin')
m.rl('L', s.t(2.4), .3, -150, -420, elbow=-1)
m.rl('R', s.t(2.4), .3, 160, -420, elbow=1)   # hands on hips
s.css += '''
    #s1-cal { left: 560px; top: 600px; width: 340px; height: 380px; overflow: hidden; text-align: center; opacity: 0; transform: rotate(5deg); }
    #s1-cal .top { background: #e8324a; color: #fff; font-size: 40px; padding: 18px 0; }
    #s1-cal .n { font-size: 190px; line-height: 1.25; } #s1-cal .k { font-family: "Nunito"; font-weight: 900; font-size: 34px; letter-spacing: .1em; color: #8a7a6a; }'''
s.html += '    <div class="card" id="s1-cal"><div class="top">NO SUGAR</div><div class="n">30</div><div class="k">DAYS</div></div>\n'
s.raw(s.t(2.6), f'tl.fromTo("#s1-cal",{{opacity:0,y:120,rotation:20}},{{opacity:1,y:0,rotation:5,duration:.35,ease:"back.out(2)",immediateRender:false}},{s.t(2.6):.3f});')
m.blink(s.t(3.3))

# 2: DAYS 1-3, holding her head
s = shot(2)
badge(s, 'DAYS 1–3', 0)
m = s.char('maya', 540, 1560, .9)
m.rl('L', 0, .01, -110, -640, elbow=-1)
m.rl('R', 0, .01, 110, -640, elbow=1)
m.face(0, 'frown')
m.look(0, -6)
for k, a in enumerate([-7, 7, -7, 6]):
    m.tilt(.15 + k * .28, .28, a, 'sine.inOut')

# 3: cravings, eyes chasing the donuts
s = shot(3)
m = s.char('maya', 540, 1500, .85)
m.rl('L', 0, .01, -260, -520, elbow=-1)
m.rl('R', 0, .01, 260, -520, elbow=1)
m.face(0, 'o')
s.O('#s3-maya-sweat', 0, .1, 0, 1)
for k, dx in enumerate([-14, 14, -14, 14]):
    m.look(.1 + k * .38, dx, .2)
m.rl('R', .5, .3, 320, -680, elbow=1)
m.rl('L', .9, .3, -320, -680, elbow=-1)
m.blink(1.48)

# 4: headache close-up with a storm cloud over her head
s = shot(4, 1.12)
m = s.char('maya', 540, 1980, 1.5)
m.face(0, 'frown', brows=(20, -20, 8))
m.rl('L', 0, .01, -110, -300, elbow=-1)
m.rl('R', 0, .01, 110, -300, elbow=1)
cloud = ('<g fill="#4a4458"><circle cx="-90" cy="0" r="70"/><circle cx="0" cy="-40" r="95"/><circle cx="100" cy="0" r="75"/><rect x="-150" y="0" width="320" height="70" rx="35"/></g>'
         '<path id="s4-zap" d="M10 60 L-30 150 L5 150 L-25 240 L50 130 L15 130 L40 60 Z" fill="#ffd43b" opacity="0"/>')
s.front += joint('s4-cloud', 540, 330, body=cloud)
for k in range(3):
    s.O('#s4-zap', .25 + k * .4, .04, 0, 1)
    s.O('#s4-zap', .35 + k * .4, .04, 1, 0)
s.P('s4-cloud', 0, 1.5, dict(tx=560, ty=345), 'sine.inOut')
for k in range(6):
    s.P('s4-maya', k * .22, .11, dict(tx=540 + (10 if k % 2 else -10)), 'none')
m.face(.8, 'flat', brows=(22, -22, 10))
m.blink(1.1)

# 5: the giant donut calls her name; she refuses
s = shot(5)
m = s.char('maya', 320, 1540, .8)
m.face(0, 'o')
m.rl('L', 0, .01, -120, -380, elbow=-1)
m.rl('R', 0, .01, 120, -380, elbow=1)
m.look(0, 14)
s.css += '''
    #s5-bub { left: 520px; top: 380px; width: 420px; padding: 26px 30px; font-size: 50px; line-height: 1.1; text-align: center; opacity: 0; }
    #s5-bub:after { content: ""; position: absolute; left: 60px; bottom: -36px; border: 22px solid transparent; border-top: 30px solid #fffaf0; }'''
s.html += '    <div class="card" id="s5-bub">PSST...<br/>EAT ME!</div>\n'
s.raw(.25, 'tl.fromTo("#s5-bub",{opacity:0,scale:.3},{opacity:1,scale:1,duration:.25,ease:"back.out(2.5)",immediateRender:false},.25);'
           'tl.to("#s5-bub",{rotation:3,duration:.15,yoyo:true,repeat:5,ease:"sine.inOut"},.6);')
m.rl('R', .9, .25, 330, -560, elbow=1, ease='back.out(2)')   # palm out: no!
m.face(1.0, 'flat', brows=(16, -16, 4))
for k, a in enumerate([-10, 10, -10, 8, 0]):
    m.tilt(1.1 + k * .18, .18, a, 'sine.inOut')

# 6: DAY 7, she bites a strawberry
s = shot(6)
badge(s, 'DAY 7', 0)
m = s.char('maya', 540, 1560, .9, propR='berry')
m.rl('R', 0, .01, 230, -520, elbow=1)
m.face(0, 'smile')
m.rl('R', 1.0, .35, 70, -600, elbow=1, ease='back.out(1.6)')
m.face(1.15, 'o')
m.rl('R', 1.55, .3, 230, -560, elbow=1)
m.face(1.7, 'grin')
m.tilt(1.85, .4, 8, 'back.out(2)')
m.blink(2.2)

# 7: close-up delight + sweetness meter
s = shot(7, 1.1)
m = s.char('maya', 540, 1960, 1.5, propR='berry')
m.rl('R', 0, .01, 230, -470, elbow=1)
m.face(0, 'grin', eyes=1.25)
m.tilt(0, .5, -6)
stars = ''.join(joint(f's7-st{k}', x, y, sx=0, sy=0, body='<path d="M0 -40 L10 -10 L40 0 L10 10 L0 40 L-10 10 L-40 0 L-10 -10 Z" fill="#ffd43b" stroke="#1a1420" stroke-width="5"/>')
                for k, (x, y) in enumerate([(250, 620), (840, 560), (200, 900), (880, 880), (640, 480)]))
s.front += stars
for k in range(5):
    s.P(f's7-st{k}', .15 + k * .17, .3, dict(sx=1, sy=1, a=90), 'back.out(3)')
s.css += '''
    #s7-meter { left: 160px; top: 300px; width: 760px; height: 130px; padding: 18px 28px; }
    #s7-meter .k { font-family: "Nunito"; font-weight: 900; font-size: 30px; letter-spacing: .14em; color: #e8324a; }
    #s7-meter .bar { margin-top: 10px; height: 40px; border-radius: 20px; background: #eadfcc; overflow: hidden; }
    #s7-fill { height: 100%; width: 100%; border-radius: 20px; background: linear-gradient(90deg, #ff7fb0, #e8324a); transform-origin: 0 50%; }'''
s.html += '    <div class="card" id="s7-meter"><div class="k">FRUIT SWEETNESS</div><div class="bar"><div id="s7-fill"></div></div></div>\n'
s.raw(0, 'tl.fromTo("#s7-meter",{y:-60,opacity:0},{y:0,opacity:1,duration:.25,ease:"back.out(2)",immediateRender:false},0);'
         'tl.fromTo("#s7-fill",{scaleX:.25},{scaleX:1,duration:1.1,ease:"power2.inOut",immediateRender:false},.4);')
m.blink(1.6)

# 8: WEEK 2, energy chart draws itself
s = shot(8, 1.04)
badge(s, 'WEEK 2', 0)
s.css += '''
    #s8-chart { left: 120px; top: 560px; width: 840px; height: 500px; opacity: 0; }
    #s8-chart svg { position: absolute; inset: 0; }
    .lg { position: absolute; font-family: "Nunito"; font-weight: 900; font-size: 30px; letter-spacing: .06em; opacity: 0; }'''
spiky = 'M40 300 L120 120 L170 380 L250 100 L300 400 L380 130 L430 390 L520 110 L570 400 L650 140 L700 380 L800 150'
flat = 'M40 250 C200 236 320 230 420 236 S640 226 800 230'
s.html += (f'    <div class="card" id="s8-chart"><svg width="840" height="500" viewBox="0 0 840 500">'
           '<path d="M40 40 V440 H810" fill="none" stroke="#c9bfae" stroke-width="6"/>'
           f'<path id="s8-red" d="{spiky}" pathLength="1" fill="none" stroke="#e8324a" stroke-width="12" stroke-linejoin="round" stroke-dasharray="1" stroke-dashoffset="1"/>'
           f'<path id="s8-green" d="{flat}" pathLength="1" fill="none" stroke="#2fae5a" stroke-width="14" stroke-linecap="butt" stroke-dasharray="1" stroke-dashoffset="1"/></svg>'
           '<div class="lg" id="s8-l1" style="left:60px;top:450px;color:#e8324a">WITH SUGAR: SPIKE, CRASH</div>'
           '<div class="lg" id="s8-l2" style="left:470px;top:180px;color:#2fae5a">NO SUGAR: STEADY</div></div>\n')
s.raw(.5, 'tl.fromTo("#s8-chart",{opacity:0,y:80},{opacity:1,y:0,duration:.3,ease:"back.out(1.6)",immediateRender:false},.3);'
          'tl.fromTo("#s8-red",{attr:{"stroke-dashoffset":1}},{attr:{"stroke-dashoffset":0},duration:.7,ease:"none",immediateRender:false},.45);'
          'tl.fromTo("#s8-l1",{opacity:0},{opacity:1,duration:.2,immediateRender:false},.7);'
          'tl.to("#s8-red",{opacity:.3,duration:.2},1.15);'
          'tl.fromTo("#s8-green",{attr:{"stroke-dashoffset":1}},{attr:{"stroke-dashoffset":0},duration:.45,ease:"power1.out",immediateRender:false},1.15);'
          'tl.fromTo("#s8-l2",{opacity:0},{opacity:1,duration:.2,immediateRender:false},1.3);')

# 9: full of energy, jumping
s = shot(9)
m = s.char('maya', 540, 1560, .88)
m.face(0, 'grin')
for k in range(3):
    a = .05 + k * .68
    s.P('s9-maya', a, .3, dict(ty=1380, sy=.9, sx=.86), 'power2.out')
    s.P('s9-maya', a + .3, .3, dict(ty=1560, sy=.88, sx=.88), 'power2.in')
    m.rl('L', a, .25, -230, -780, elbow=-1)
    m.rl('R', a, .25, 230, -780, elbow=1)
    m.rl('L', a + .35, .25, -300, -560, elbow=-1)
    m.rl('R', a + .35, .25, 300, -560, elbow=1)
m.blink(1.0)

# 10: WEEK 3, the tooth; Maya points at it
s = shot(10)
badge(s, 'WEEK 3', 0)
m = s.char('maya', 230, 1620, .6)
m.face(0, 'grin')
m.rl('R', .4, .3, 330, -700, elbow=1, ease='back.out(2)')
m.rl('L', 0, .01, -120, -380, elbow=-1)
m.look(.4, 14)
m.blink(1.3)

# 11: cavity bacteria lose their food and leave
s = shot(11)


def germ(k):
    spikes = ''.join(f'<circle cx="{round(52 * math.cos(a * .785), 1)}" cy="{round(52 * math.sin(a * .785), 1)}" r="12" fill="#5bb33a"/>' for a in range(8))
    return (spikes + '<circle r="50" fill="#7bd35a"/><circle cx="-16" cy="-8" r="11" fill="#fff"/><circle cx="16" cy="-8" r="11" fill="#fff"/>'
            '<circle cx="-14" cy="-6" r="5" fill="#1a1420"/><circle cx="18" cy="-6" r="5" fill="#1a1420"/>'
            '<path d="M-30 -26 L-6 -18 M30 -26 L6 -18" stroke="#1a1420" stroke-width="6" stroke-linecap="round"/>'
            f'<path id="s11-g{k}-h" d="M-16 18 Q0 32 16 18" fill="none" stroke="#1a1420" stroke-width="6" stroke-linecap="round"/>'
            f'<path id="s11-g{k}-s" d="M-16 28 Q0 12 16 28" fill="none" stroke="#1a1420" stroke-width="6" stroke-linecap="round" opacity="0"/>')


GERMS = [(250, 700), (830, 760), (220, 1080), (860, 1060)]
s.front += ''.join(joint(f's11-g{k}', x, y, sx=0, sy=0, body=germ(k)) for k, (x, y) in enumerate(GERMS))
for k, (x, y) in enumerate(GERMS):
    s.P(f's11-g{k}', .1 + k * .12, .3, dict(sx=1, sy=1), 'back.out(3)')
    for j in range(3):
        s.P(f's11-g{k}', .5 + k * .1 + j * .4, .2, dict(ty=y - 30), 'power2.out')
        s.P(f's11-g{k}', .7 + k * .1 + j * .4, .2, dict(ty=y), 'power2.in')
    s.O(f'#s11-g{k}-h', s.t(23.0), .05, 1, 0)
    s.O(f'#s11-g{k}-s', s.t(23.0), .05, 0, 1)
    s.P(f's11-g{k}', s.t(23.5) + k * .08, .6, dict(tx=-200 if x < 540 else 1280, ty=y + 300, a=-200 if x < 540 else 200, sx=.6, sy=.6), 'power2.in')

# 12: DAY 30, calendar flips to 30
s = shot(12)
badge(s, 'DAY 30', 0)
m = s.char('maya', 300, 1580, .82)
m.face(0, 'smile')
m.rl('L', 0, .01, -120, -380, elbow=-1)
m.rl('R', 0, .01, 120, -380, elbow=1)
s.css += '''
    #s12-cal { left: 560px; top: 640px; width: 340px; height: 380px; overflow: hidden; text-align: center; transform: rotate(-4deg); opacity: 0; }
    #s12-cal .top { background: #2fae5a; color: #fff; font-size: 40px; padding: 18px 0; }
    #s12-n { font-size: 190px; line-height: 1.25; }
    #s12-ok { position: absolute; right: 18px; bottom: 14px; width: 110px; height: 110px; border-radius: 55px; background: #2fae5a; color: #fff; font-size: 80px; line-height: 110px; opacity: 0; }'''
s.html += '    <div class="card" id="s12-cal"><div class="top">NO SUGAR</div><div id="s12-n">1</div><div id="s12-ok">✓</div></div>\n'
s.js_extra = ['''      const cn = document.getElementById("s12-n"), cv = { v: 1 };
      tl.fromTo("#s12-cal", { opacity: 0, x: 200 }, { opacity: 1, x: 0, duration: .3, ease: "back.out(1.8)", immediateRender: false }, .5);
      tl.fromTo(cv, { v: 1 }, { v: 30, duration: .9, ease: "power2.in", immediateRender: false, onUpdate: () => { cn.textContent = Math.round(cv.v); } }, .8);
      tl.fromTo("#s12-ok", { opacity: 0, scale: 3 }, { opacity: 1, scale: 1, duration: .25, ease: "back.out(2.5)", immediateRender: false }, 1.75);''']
m.rl('L', 1.8, .3, -230, -780, elbow=-1, ease='back.out(2)')
m.rl('R', 1.8, .3, 230, -780, elbow=1, ease='back.out(2)')
m.face(1.85, 'grin')
m.blink(2.3)

# 13: belly fat: a tape measure around her waist tightens
s = shot(13)
m = s.char('maya', 540, 1640, 1.0)
m.face(0, 'smile')
m.look(0, 0)
m.rl('L', 0, .01, -200, -360, elbow=-1)
m.rl('R', 0, .01, 200, -360, elbow=1)
tape = ('<ellipse cx="0" cy="0" rx="128" ry="34" fill="none" stroke="#f2c94c" stroke-width="18"/>'
        '<path d="M-110 -18 v14 M-70 -30 v14 M-30 -34 v14 M10 -34 v14 M50 -30 v14 M90 -22 v14" stroke="#1a1420" stroke-width="4"/>')
s.front += joint('s13-tape', 540, 1640 - 330, body=tape)
s.P('s13-tape', .3, 1.0, dict(sx=.86), 'power2.inOut')
m.face(.6, 'o')
m.face(1.1, 'grin')
m.tilt(1.25, .3, 6)
s.css += '''
    #s13-tag { left: 560px; top: 640px; padding: 14px 26px; font-size: 56px; color: #2fae5a; opacity: 0; transform: rotate(6deg); }'''
s.html += '    <div class="card" id="s13-tag">BELLY FAT ↓</div>\n'
s.raw(.9, 'tl.fromTo("#s13-tag",{opacity:0,scale:.4},{opacity:1,scale:1,duration:.25,ease:"back.out(2.4)",immediateRender:false},.9);')

# 14: a happy liver sheds its fat
s = shot(14)
liver = ('<path d="M-260 -40 Q-250 -150 -60 -150 Q170 -160 250 -90 Q300 -40 220 20 Q80 120 -120 140 Q-260 140 -260 -40 Z" fill="#a8323a" stroke="#6e1f25" stroke-width="10"/>'
         '<ellipse cx="-80" cy="-30" rx="18" ry="24" fill="#1a1420"/><ellipse cx="40" cy="-30" rx="18" ry="24" fill="#1a1420"/>'
         '<circle cx="-74" cy="-38" r="6" fill="#fff"/><circle cx="46" cy="-38" r="6" fill="#fff"/>'
         '<path id="s14-sad" d="M-60 50 Q-20 20 20 50" fill="none" stroke="#1a1420" stroke-width="10" stroke-linecap="round"/>'
         '<path id="s14-happy" d="M-70 30 Q-20 80 30 30" fill="none" stroke="#1a1420" stroke-width="10" stroke-linecap="round" opacity="0"/>')
FAT = [(-190, -60), (170, -70), (-150, 70), (120, 60), (-10, -120), (210, 0)]
s.front += joint('s14-liver', 540, 820, sx=.2, sy=.2, body=liver + ''.join(
    joint(f's14-f{k}', x, y, body='<circle r="34" fill="#ffe08a" stroke="#d6a93a" stroke-width="6"/><circle cx="-10" cy="-10" r="9" fill="#fff6cf"/>') for k, (x, y) in enumerate(FAT)))
s.P('s14-liver', 0, .35, dict(sx=1.25, sy=1.25), 'back.out(2)')
for k in range(len(FAT)):
    s.P(f's14-f{k}', .55 + k * .17, .16, dict(sx=1.4, sy=1.4), 'power2.out')
    s.P(f's14-f{k}', .71 + k * .17, .1, dict(sx=0, sy=0), 'power2.in')
s.O('#s14-sad', 1.55, .08, 1, 0)
s.O('#s14-happy', 1.55, .08, 0, 1)
s.P('s14-liver', 1.55, .3, dict(sx=1.32, sy=1.18), 'back.out(3)')
s.css += '    #s14-lbl { left: 340px; top: 1010px; width: 400px; padding: 12px 0; text-align: center; font-size: 46px; color: #a8323a; }'
s.html += '    <div class="card" id="s14-lbl">LIVER</div>\n'

# 15: CTA
s = shot(15, 1.05)
m = s.char('maya', 540, 1600, .9)
m.face(0, 'smile', brows=(-12, 4, -6))
m.rl('L', 0, .01, -200, -360, elbow=-1)
m.rl('R', 0, .01, 200, -360, elbow=1)
m.tilt(.3, .4, -6)
m.rl('R', 1.2, .3, 330, -650, elbow=1, ease='back.out(2)')
m.face(1.3, 'grin')
m.blink(2.4)
m.blink(3.6)
s.css += '''
    #s15-cta { left: 150px; top: 330px; width: 780px; padding: 26px 20px; text-align: center; font-size: 58px; line-height: 1.15; opacity: 0; }
    #s15-cta b { color: #e8324a; font-weight: inherit; }
    #s15-arr { position: absolute; left: 500px; top: 560px; width: 80px; height: 90px; opacity: 0; }'''
s.html += ('    <div class="card" id="s15-cta">COMMENT THE DAY<br/>YOU\'D <b>GIVE UP</b></div>'
           '<svg id="s15-arr" viewBox="0 0 80 90"><path d="M40 0 V70 M10 45 L40 80 L70 45" fill="none" stroke="#fffaf0" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')
s.raw(2.0, 'tl.fromTo("#s15-cta",{opacity:0,scale:.6},{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)",immediateRender:false},2.0);'
           'tl.fromTo("#s15-arr",{opacity:0,y:-20},{opacity:1,y:0,duration:.3,immediateRender:false},2.3);'
           'tl.to("#s15-arr",{y:18,duration:.35,yoyo:true,repeat:3,ease:"sine.inOut"},2.6);')

# every shot slowly pushes in about the frame centre
for sc in shots:
    sc.back = (f'<g id="{sc.id}-cam" data-tx="540" data-ty="960" data-a="0" data-sx="1" data-sy="1" transform="translate(540 960) rotate(0) scale(1 1)">'
               '<g transform="translate(-540 -960)">' + sc.back)
    sc.front += '</g></g>'
    sc.P(f'{sc.id}-cam', 0, sc.dur, dict(sx=sc.zoom, sy=sc.zoom), 'none')

# ---------------------------------------------------------------- captions + cut flashes
cap_css = '''
    #root { position: absolute; inset: 0; }
    .cap { position: absolute; left: 0; width: 1080px; top: 1150px; text-align: center; font-family: "Archivo Black"; font-size: 58px; line-height: 1.1;
      color: #fff; opacity: 0; white-space: nowrap; -webkit-text-stroke: 13px #1a1420; paint-order: stroke fill; }
    .cap b { color: #ffd43b; font-weight: inherit; }
    #flash { position: absolute; inset: 0; background: #fff; opacity: 0; }'''
cap_html, cap_js = '    <div id="flash"></div>\n', ''
for c in CUTS[1:-1]:
    cap_js += f'      tl.fromTo("#flash", {{ opacity: .55 }}, {{ opacity: 0, duration: .14, ease: "power2.out", immediateRender: false }}, {c});\n'
for i, (a, b, txt) in enumerate(CAPS):
    cap_html += f'    <div class="cap" id="cap{i}">{txt}</div>\n'
    if a == 0:
        cap_js += f'      tl.set("#cap{i}", {{ opacity: 1 }}, 0);\n'   # frame 0 is the thumbnail: the hook is on screen
    else:
        cap_js += f'      tl.fromTo("#cap{i}", {{ opacity: 0, scale: .8, y: 20 }}, {{ opacity: 1, scale: 1, y: 0, duration: .12, ease: "back.out(2.4)", immediateRender: false }}, {a});\n'
    cap_js += (f'      tl.to("#cap{i}", {{ opacity: 0, duration: .06 }}, {b - .06:.3f});\n'
               f'      tl.set("#cap{i}", {{ opacity: 0, visibility: "hidden" }}, {b:.3f});\n')
captions = f'''<template>
  <style>{cap_css}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{cap_html}  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
{cap_js}      tl.set({{}}, {{}}, {TOTAL});
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
'''

# ---------------------------------------------------------------- root
sfx = [('impact-bass-1', 0, 1.6, .35), ('whoosh', 2.12, .57, .4), ('pop', 2.6, .4, .4), ('pop', 3.8, .4, .45), ('declined', 6.95, .1, .3),
       ('declined', 7.35, .1, .25), ('pop', 8.45, .4, .35), ('pop', 10.35, .4, .45), ('pop', 11.5, .4, .3), ('ding', 13.1, .55, .35),
       ('pop', 15.05, .4, .45), ('writing', 15.8, 1.1, .35), ('pop', 19.3, .4, .45), ('whoosh-short', 23.5, .57, .35), ('pop', 24.55, .4, .45),
       ('typing', 25.35, .9, .3), ('ding', 26.3, .55, .4), ('pop', 28.0, .4, .3), ('ding', 30.3, .55, .3), ('pop', 32.7, .4, .4)]
for k in range(6):
    sfx.append(('pop', round(28.75 + .55 + k * .17, 2), .3, .2))
for c in CUTS[1:-1]:
    sfx.append(('whoosh-short', round(c - .12, 2), .5, .18))
ext = {'pop': 'wav', 'ding': 'wav', 'declined': 'wav', 'writing': 'wav'}
audio = ''
for i, (st, ln) in enumerate(zip(VO, VO_LEN)):
    audio += f'      <audio id="vo{i + 1}" class="clip" src="assets/voice/l{i + 1}.wav" data-start="{st}" data-duration="{ln}" data-volume="1.3" data-track-index="4"></audio>\n'
for i, (name, at, dur, vol) in enumerate(sfx):
    audio += f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{name}.{ext.get(name, "mp3")}" data-start="{at}" data-duration="{dur}" data-volume="{vol}" data-track-index="{2 + i % 2}"></audio>\n'
audio += f'      <audio id="music" class="clip" src="assets/music/bgm-sneaky-snitch.mp3" data-start="0" data-duration="{TOTAL}" data-volume="0.15" data-track-index="5"></audio>\n'
hosts = (f'      <div id="world" class="clip" data-composition-id="world" data-composition-src="compositions/world.html" data-start="0" data-duration="{TOTAL}" '
         f'data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>\n')
hosts += ''.join(f'      <div id="{sc.id}" class="clip" data-composition-id="{sc.id}" data-composition-src="compositions/{sc.id}.html" data-start="{sc.start}" '
                 f'data-duration="{sc.dur}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>\n' for sc in shots)
index = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script src="assets/lib/three.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{hosts}      <div id="caps" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="6" data-track-kind="captions" data-width="{W}" data-height="{H}"></div>
{audio}    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''

os.makedirs('compositions', exist_ok=True)
for f in os.listdir('compositions'):
    os.remove(os.path.join('compositions', f))
for sc in shots:
    open(f'compositions/{sc.id}.html', 'w').write(sc.render())
open('compositions/world.html', 'w').write(world)
open('compositions/captions.html', 'w').write(captions)
open('index.html', 'w').write(index)
print('built', len(shots), 'shots')

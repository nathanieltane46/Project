"""Generates index.html + compositions for 'What if you jumped into a hole through the Earth?'.
3D world (Three.js, compositions/world.html) behind 2D SVG character scenes (rig.py). Edit here and re-run: python3 build.py"""
import math, os
from rig import W, H, Scene, PROPS, joint

TOTAL = 27.0
VO = [0.15, 3.4, 6.35, 9.8, 13.8, 17.9, 22.05]
VO_LEN = [3.2, 2.88, 3.33, 3.93, 3.99, 3.99, 3.67]
TA, TC, TB = 3.3, 10.6, 17.9          # tunnel entry, centre of the Earth, tunnel exit
GLOBE_END = 19.55
SCENES = [('s1', 0, TA), ('s2', TA, TB), ('s3', TB, GLOBE_END), ('s4', GLOBE_END, TOTAL)]
CAPS = [(0, 1.42, 'YOU JUMP INTO A HOLE'), (1.71, 2.36, 'THAT GOES STRAIGHT'), (2.46, 3.3, 'THROUGH THE <b>EARTH.</b>'),
        (3.4, 4.0, 'FOR THE FIRST'), (4.0, 4.69, 'FEW SECONDS,'), (4.96, 6.2, "IT'S JUST <b>SKYDIVING.</b>"),
        (6.35, 7.45, 'THEN THE WALLS START'), (7.54, 8.1, '<b>GLOWING.</b>'), (8.31, 9.65, '<b>5,000</b> DEGREES.'),
        (9.8, 10.5, 'AT THE CORE,'), (10.61, 11.75, "YOU'RE MOVING AT"), (11.79, 13.65, '<b>28,000 KM/H.</b>'),
        (13.8, 14.4, 'BUT NOW,'), (14.45, 15.5, 'GRAVITY PULLS YOU'), (15.6, 16.15, '<b>BACKWARDS.</b>'), (16.2, 16.9, 'SO YOU START'),
        (16.9, 17.75, '<b>SLOWING DOWN.</b>'),
        (17.9, 19.25, '<b>42 MINUTES</b> LATER,'), (19.55, 20.2, 'YOU POP OUT'), (20.3, 21.0, 'ON THE OTHER SIDE'), (21.0, 21.9, 'OF THE <b>PLANET.</b>'),
        (22.05, 22.7, 'AND IF NOBODY'), (22.7, 23.45, 'GRABS YOU,'), (23.53, 24.15, 'YOU FALL'), (24.2, 24.95, 'RIGHT BACK IN.'), (25.1, 26.95, '<b>FOREVER.</b>')]

PROPS['icecream'] = ('<path d="M-22 -6 L0 56 L22 -6 Z" fill="#d9a35a"/><path d="M-12 6 L8 30 M10 4 L-6 30" stroke="#b07c3a" stroke-width="4"/>'
                     '<circle cx="0" cy="-22" r="25" fill="#ff9ec4"/><circle cx="-6" cy="-50" r="20" fill="#fff3d6"/>')


# depth along the tunnel (0 surface .. 1 far surface); world.html uses the same formula
def u_at(t):
    t = min(max(t, TA), TB)
    return .5 * (t - TA) / (TC - TA) if t < TC else .5 + .5 * (t - TC) / (TB - TC)


def depth_frac(t):
    u = u_at(t)
    return .75 * (1 - math.cos(math.pi * u)) / 2 + .25 * u


def layer(t):
    g = 1 - abs(1 - 2 * depth_frac(t))
    return 'CRUST' if g < .07 else 'MANTLE' if g < .55 else 'OUTER CORE' if g < .8 else 'INNER CORE'


assert depth_frac(TA) == 0 and abs(depth_frac(TC) - .5) < 1e-9 and abs(depth_frac(TB) - 1) < 1e-9
assert all(depth_frac(TA + i * .05) <= depth_frac(TA + (i + 1) * .05) for i in range(300))  # monotonic

# ---------------------------------------------------------------- 3D world
WORLD_JS = r'''
(function () {
  const W = 1080, H = 1920, R = 3.2, LEN = 400, TA = %TA%, TC = %TC%, TB = %TB%, GE = %GE%, BX = 1000, GX = -1000;
  const canvas = document.getElementById("gl");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  function rng(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const C = (h) => new THREE.Color(h);
  const STOPS = [[0, "#5a4a3c"], [.05, "#7a6450"], [.08, "#8a2c14"], [.45, "#e0561a"], [.6, "#ff9a2a"], [.8, "#ffd060"], [1, "#fff6d0"]].map(([g, h]) => [g, C(h)]);
  function layerCol(g) { for (let i = 1; i < STOPS.length; i++) if (g <= STOPS[i][0]) {
    const [g0, c0] = STOPS[i - 1], [g1, c1] = STOPS[i]; return c0.clone().lerp(c1, (g - g0) / (g1 - g0)); } return STOPS[STOPS.length - 1][1].clone(); }
  const gOf = (f) => 1 - Math.abs(1 - 2 * f);
  const uAt = (t) => { t = Math.min(Math.max(t, TA), TB); return t < TC ? .5 * (t - TA) / (TC - TA) : .5 + .5 * (t - TC) / (TB - TC); };
  const depthFrac = (t) => { const u = uAt(t); return .75 * (1 - Math.cos(Math.PI * u)) / 2 + .25 * u; };
  const ease = (x) => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);

  // rock wall texture: one row per depth, strata streaks and grain
  function wallTexture(len, dark) {
    const cw = 128, ch = 2048, cv = document.createElement("canvas"); cv.width = cw; cv.height = ch;
    const ctx = cv.getContext("2d"), img = ctx.createImageData(cw, ch), r = rng(7);
    for (let y = 0; y < ch; y++) {
      const f = y / (ch - 1) * len, g = gOf(f), base = dark ? C("#3a3028") : layerCol(g);
      const strata = .82 + .18 * Math.sin(y * .9 + Math.sin(y * .13) * 3);
      for (let x = 0; x < cw; x++) {
        const k = strata * (.86 + .28 * r()), i = (y * cw + x) * 4;
        img.data[i] = Math.min(255, base.r * 255 * k); img.data[i + 1] = Math.min(255, base.g * 255 * k);
        img.data[i + 2] = Math.min(255, base.b * 255 * k); img.data[i + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
    const tex = new THREE.CanvasTexture(cv); tex.wrapS = THREE.RepeatWrapping; tex.repeat.set(3, 1); tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }
  function tube(len, dark) {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(R, R, len, 48, 1, true),
      new THREE.MeshBasicMaterial({ map: wallTexture(dark ? 1 : 1, dark), side: THREE.BackSide }));
    m.position.y = -len / 2;
    if (dark) for (const [r, o] of [[R * .95, .25], [R * .6, .5], [R * .32, 1]]) {
      const glow = new THREE.Mesh(new THREE.CircleGeometry(r, 32), new THREE.MeshBasicMaterial({ color: "#ffa23a", fog: false, side: THREE.DoubleSide, transparent: true, opacity: o }));
      glow.rotation.x = Math.PI / 2; glow.position.y = -len / 2 + (1 - o) * .2; m.add(glow); }   // the far-off core glows at the bottom
    return m;
  }

  // ---- tunnel
  const sT = new THREE.Scene(); sT.fog = new THREE.Fog(0x000000, 1, 45);
  sT.add(tube(LEN, false));
  for (let y = 4; y < LEN; y += 5) {
    const c = layerCol(gOf(y / LEN)).multiplyScalar(1.35);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(R - .04, .09, 6, 48), new THREE.MeshBasicMaterial({ color: c }));
    ring.rotation.x = Math.PI / 2; ring.position.y = -y; sT.add(ring);
  }
  { const r = rng(11), n = 900, pos = new Float32Array(n * 3), col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const a = r() * 6.283, rad = .9 + r() * 2, y = -r() * LEN;
      pos.set([Math.cos(a) * rad, y, Math.sin(a) * rad], i * 3);
      const c = layerCol(gOf(-y / LEN)).lerp(C("#ffffff"), .35); col.set([c.r, c.g, c.b], i * 3); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
    sT.add(new THREE.Points(geo, new THREE.PointsMaterial({ size: .09, vertexColors: true }))); }

  // ---- shared surface pieces
  function holeSurface(scene, x, ground, dirt, seed, trees) {
    const g = new THREE.Group(); g.position.x = x; scene.add(g);
    const lam = (c) => new THREE.MeshLambertMaterial({ color: c });
    const gr = new THREE.Mesh(new THREE.RingGeometry(R + 1.2, 160, 64, 1), lam(ground)); gr.rotation.x = -Math.PI / 2; g.add(gr);
    const dr = new THREE.Mesh(new THREE.RingGeometry(R, R + 1.3, 64, 1), lam(dirt)); dr.rotation.x = -Math.PI / 2; dr.position.y = .01; g.add(dr);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(R + .05, .22, 10, 64), lam("#6b4a30")); rim.rotation.x = Math.PI / 2; g.add(rim);
    const stub = tube(40, true); g.add(stub);
    const r = rng(seed);
    for (let i = 0; i < 22; i++) {
      const a = r() * 6.283, d = 12 + r() * 50, s = .8 + r() * .9, t = trees(lam, s, r); t.position.set(Math.cos(a) * d, 0, Math.sin(a) * d - 6);
      if (t.position.z > 4 && Math.abs(t.position.x) < 10) continue; g.add(t);
    }
    return g;
  }
  const pine = (lam, s) => { const t = new THREE.Group();
    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(.25 * s, .3 * s, 1.6 * s, 8), lam("#7a5232")); trunk.position.y = .8 * s; t.add(trunk);
    for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry((1.6 - k * .35) * s, 2 * s, 9), lam(k % 2 ? "#3f8f3e" : "#2f7a35"));
      c.position.y = (2.2 + k * 1.1) * s; t.add(c); } return t; };
  const palm = (lam, s, r) => { const t = new THREE.Group(), lean = (r() - .5) * .5;
    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(.18 * s, .3 * s, 5 * s, 8), lam("#8a6a48")); trunk.position.y = 2.5 * s; trunk.rotation.z = lean; t.add(trunk);
    for (let k = 0; k < 6; k++) { const leaf = new THREE.Mesh(new THREE.BoxGeometry(2.6 * s, .08, .55 * s), lam("#2f6f4e"));
      leaf.position.set(-Math.sin(lean) * 5 * s + Math.cos(k) * 1.1 * s, 5 * s - .3, Math.sin(k) * 1.1 * s); leaf.rotation.set(0, k * 1.05, -.35); t.add(leaf); }
    return t; };

  // ---- surface A: sunny meadow
  const sA = new THREE.Scene(); sA.background = C("#8fd3ff"); sA.fog = new THREE.Fog(0x8fd3ff, 30, 150);
  sA.add(new THREE.HemisphereLight(0xdff4ff, 0x4a7a3a, 1.6));
  { const d = new THREE.DirectionalLight(0xfff1d6, 2.2); d.position.set(6, 12, 8); sA.add(d); }
  holeSurface(sA, 0, "#62b84f", "#8a6a48", 3, pine);
  { const r = rng(5); for (let i = 0; i < 7; i++) { const cl = new THREE.Group();
      for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(new THREE.SphereGeometry(2 + r() * 1.5, 12, 10), new THREE.MeshLambertMaterial({ color: "#ffffff", emissive: "#bfe6ff", emissiveIntensity: .5 }));
        b.position.set(k * 2.4, r(), r()); cl.add(b); }
      cl.scale.set(1.4, .7, 1); cl.position.set(-60 + i * 22 + r() * 8, 28 + r() * 14, -70 - r() * 30); sA.add(cl); } }

  // ---- surface B: the far side, at night
  const sB = new THREE.Scene(); sB.background = C("#0f1838"); sB.fog = new THREE.Fog(0x0f1838, 30, 140);
  sB.add(new THREE.HemisphereLight(0xb8c8ff, 0x4a4560, 2.1));
  { const d = new THREE.DirectionalLight(0xc8d6ff, 1.6); d.position.set(BX - 10, 14, -6); sB.add(d); }
  holeSurface(sB, BX, "#d8c08e", "#8a6a48", 9, palm);
  { const sea = new THREE.Mesh(new THREE.PlaneGeometry(600, 200), new THREE.MeshLambertMaterial({ color: "#1d3e6e" }));
    sea.rotation.x = -Math.PI / 2; sea.position.set(BX, .02, -130); sB.add(sea);
    const moon = new THREE.Mesh(new THREE.SphereGeometry(7, 24, 16), new THREE.MeshBasicMaterial({ color: "#fff4cf" }));
    moon.position.set(BX + 28, 42, -150); sB.add(moon); }
  function stars(scene, cx, seed) { const r = rng(seed), n = 500, p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const a = r() * 6.283, e = .05 + r() * 1.4, d = 180;
      p.set([cx + Math.cos(a) * Math.cos(e) * d, Math.sin(e) * d, Math.sin(a) * Math.cos(e) * d], i * 3); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(p, 3));
    scene.add(new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xffffff, size: 1.1, fog: false }))); }
  stars(sB, BX, 21);

  // ---- globe cutaway
  const sG = new THREE.Scene(); sG.background = C("#0b0f24"); stars(sG, GX, 33);
  sG.add(new THREE.HemisphereLight(0xffffff, 0x223355, 1.4));
  { const d = new THREE.DirectionalLight(0xffffff, 2); d.position.set(GX + 8, 6, 10); sG.add(d); }
  const globe = new THREE.Group(); globe.position.x = GX; globe.rotation.z = .35; sG.add(globe);
  { const cv = document.createElement("canvas"); cv.width = 512; cv.height = 256; const ctx = cv.getContext("2d"), r = rng(41);
    ctx.fillStyle = "#2a6fd6"; ctx.fillRect(0, 0, 512, 256); ctx.fillStyle = "#3fae5a";
    for (let i = 0; i < 60; i++) { const x = r() * 512, y = 40 + r() * 176, s = 8 + r() * 26; ctx.beginPath(); ctx.ellipse(x, y, s * 1.4, s, r() * 3, 0, 6.283); ctx.fill(); }
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    const shell = (r, mat, order) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 32), mat); m.renderOrder = order; globe.add(m); return m; };
    shell(1.3, new THREE.MeshBasicMaterial({ color: "#fff2a8" }), 0);
    shell(2.5, new THREE.MeshBasicMaterial({ color: "#ffb43a", transparent: true, opacity: .55, depthWrite: false }), 1);
    shell(4.3, new THREE.MeshBasicMaterial({ color: "#e0561a", transparent: true, opacity: .3, depthWrite: false }), 2);
    shell(5, new THREE.MeshLambertMaterial({ map: tex, transparent: true, opacity: .32, depthWrite: false }), 3);
    const path = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, 11.2, 8), new THREE.MeshBasicMaterial({ color: "#ffffff" })); path.renderOrder = 4; globe.add(path); }
  const dot = new THREE.Mesh(new THREE.SphereGeometry(.45, 16, 12), new THREE.MeshBasicMaterial({ color: "#ff3b3b", depthTest: false, transparent: true })); dot.renderOrder = 5; globe.add(dot);

  // ---- camera
  const cam = new THREE.PerspectiveCamera(55, W / H, .05, 400), probe = new THREE.PerspectiveCamera();
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  function aim(pos, target, up) { probe.position.copy(pos); probe.up.copy(up); probe.lookAt(target); return probe.quaternion.clone(); }
  function pose(pos, q) { cam.position.copy(pos); cam.quaternion.copy(q); }
  const spinUp = (t) => { const a = (t - TA) * .35; return V(Math.sin(a), 0, -Math.cos(a)); };

  function renderAt(t) {
    let scene;
    if (t < TA) {                       // meadow: push in, then tip over the hole and drop in
      scene = sA;
      const k = ease(t / 2.2), p1 = V(0, 4.6 + 1.6 * k, 11 - 4 * k), q1 = aim(p1, V(0, 2.4 - 2.4 * k, 0), V(0, 1, 0));
      if (t < 2.2) pose(p1, q1);
      else if (t < 2.85) { const m = ease((t - 2.2) / .65), p = p1.clone().lerp(V(0, 7, .01), m); pose(p, aim(p, V(0, 0, 0), V(0, 0, -1))); }
      else { const m = ease((t - 2.85) / (TA - 2.85)), p = V(0, 7 - 7.2 * m, .01); pose(p, aim(p, V(0, p.y - 10, 0), V(0, 0, -1))); }
    } else if (t < TB) {                // the fall
      scene = sT;
      const f = depthFrac(t), y = -f * LEN, c = layerCol(gOf(f)).multiplyScalar(.3 + .7 * gOf(f));
      scene.fog.color.copy(c); scene.background = c;
      pose(V(0, y, 0), aim(V(0, y, 0), V(0, y - 10, 0), spinUp(t)));
    } else if (t < GE) {                // globe cutaway, the dot crosses the planet
      scene = sG;
      const k = ease((t - TB) / (GE - TB - .15));
      dot.position.set(0, 5 - 10 * k, 0); globe.rotation.y = .6 + (t - TB) * .5;
      const d = 21 - 2.5 * ease((t - TB) / (GE - TB));
      pose(V(GX, 1.5, d), aim(V(GX, 1.5, d), V(GX, 0, 0), V(0, 1, 0)));
    } else {                            // far side at night; at the end dive back into the hole
      scene = sB;
      const k = ease((t - GE) / 4.6), p1 = V(BX, 2.4 + .3 * k, 9 - .6 * k), q1 = aim(p1, V(BX, 1.4, 0), V(0, 1, 0));
      if (t < 24.9) pose(p1, q1);
      else { const m = ease((t - 24.9) / 1.4), m2 = ease((t - 25.9) / 1.0), q2 = aim(V(BX, 0, 0), V(BX, -10, 0), V(0, 0, -1));
        const p = p1.clone().lerp(V(BX, 6, .01), m); p.y -= 13 * m2; pose(p, q1.slerp(q2, m)); }
    }
    renderer.render(scene, cam);
  }
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  renderAt(0);
  const tl = gsap.timeline({ paused: true }); tl.set({}, {}, %TOTAL%);
  window.__timelines["world"] = tl;
})();
'''
world = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; background: #000; }}
    #gl {{ position: absolute; inset: 0; width: {W}px; height: {H}px; }}
  </style>
  <div id="root" data-composition-id="world" data-width="{W}" data-height="{H}">
    <canvas id="gl" width="{W}" height="{H}"></canvas>
  </div>
  <script>{WORLD_JS.replace('%TA%', str(TA)).replace('%TC%', str(TC)).replace('%TB%', str(TB)).replace('%GE%', str(GLOBE_END)).replace('%TOTAL%', str(TOTAL))}</script>
</template>
'''

scenes = {}


def spin_wrap(sc, ch, cx, cy):
    """Wrap a character in a group that can rotate about a screen point (her middle, not her feet)."""
    svg = ch.svg
    ch.svg = lambda: f'<g id="{sc.id}-spin" data-tx="0" data-ty="0" data-a="0" data-sx="1" data-sy="1" transform="rotate(0 {cx} {cy})">{svg()}</g>'


# S1 hook: Maya mid-leap over the hole
s1 = Scene('s1', 0, TA)
maya1 = s1.char('maya', 540, 1180, .82)
maya1.rl('L', 0, .01, -230, -760, elbow=-1)
maya1.rl('R', 0, .01, 230, -760, elbow=1)
maya1.face(0, 'grin')
s1.P(maya1.id, 0, 1.3, dict(ty=1120), 'power1.out')
maya1.look(1.35, 0)
maya1.face(1.4, 'o')
maya1.rl('L', 1.4, .3, -260, -560, elbow=-1, ease='back.out(2)')
maya1.rl('R', 1.4, .3, 260, -560, elbow=1, ease='back.out(2)')
maya1.blink(.8)
maya1.face(2.2, 'grin')
maya1.rl('L', 2.2, .3, -200, -780, elbow=-1)
maya1.rl('R', 2.2, .3, 200, -780, elbow=1)
s1.P(maya1.id, 2.2, 1.0, dict(tx=540, ty=1010, sx=.12, sy=.12, a=18), 'power2.in')
s1.O(f'#{maya1.id}', 3.05, .2, 1, 0)
scenes['s1'] = s1

# S2: the fall, with a live gauge
s2 = Scene('s2', TA, TB)
maya2 = s2.char('maya', 540, 1080, .3)
spin_wrap(s2, maya2, 540, 790)
maya2.rl('L', 0, .01, -300, -600, elbow=-1)
maya2.rl('R', 0, .01, 300, -600, elbow=1)
maya2.face(0, 'grin')
s2.P(maya2.id, 0, .5, dict(sx=.72, sy=.72), 'back.out(1.6)')
# arm flails while falling
for i, t in enumerate([.9, 1.9, 2.9, 4.1, 5.3, 6.6, 7.6, 9.6, 10.9, 12.1, 13.3]):
    up = i % 2
    maya2.rl('L', t, .45, -280, -700 if up else -560, elbow=-1, ease='sine.inOut')
    maya2.rl('R', t + .1, .45, 280, -560 if up else -700, elbow=1, ease='sine.inOut')
for i, t in enumerate([.6, 1.8, 3.0, 4.2, 5.4, 6.6]):
    s2.P(maya2.id, t, 1.2, dict(a=6 if i % 2 else -6), 'sine.inOut')
s2.P(maya2.id, 7.8, .3, dict(a=0))
maya2.blink(1.4)
t = s2.t
maya2.face(t(6.4), 'o')
s2.O(f'#{maya2.id}-sweat', t(6.5), .15, 0, 1)
maya2.face(t(8.35), 'frown')
maya2.blink(t(9.2))
maya2.face(t(9.85), 'o')
maya2.face(t(11.8), 'grin')
s2.raw(t(11.8), f'tl.fromTo("#{s2.id}-shake",{{x:0}},{{x:10,duration:.04,yoyo:true,repeat:23,ease:"none",immediateRender:false}},{t(11.8):.3f});')
maya2.face(t(13.85), 'flat')
s2.O(f'#{maya2.id}-sweat', t(13.9), .2, 1, 0)
maya2.look(t(14.3), -10)
s2.raw(t(14.45), f'tl.fromTo("#{s2.id}-spin",{{attr:{{transform:"rotate(0 540 790)"}}}},{{attr:{{transform:"rotate(180 540 790)"}},duration:1.3,ease:"power2.inOut",immediateRender:false}},{t(14.45):.3f});')
maya2.look(t(15.8), 0)
maya2.face(t(16.3), 'smile')
maya2.blink(t(17.0))
labels = []
for k in range(int((TB - TA) / .05) + 1):
    tt = TA + k * .05
    if not labels or labels[-1][1] != layer(tt):
        labels.append((tt, layer(tt)))
s2.css = '''
    #s2-shake { position: absolute; inset: 0; }
    .hud { position: absolute; top: 300px; width: 340px; height: 124px; border-radius: 26px; background: rgba(16,12,20,.72); color: #fff; padding: 16px 26px; }
    .hud .k { font-family: "Nunito"; font-weight: 800; font-size: 28px; letter-spacing: .12em; color: #ffd43b; }
    .hud .v { font-size: 46px; line-height: 1.3; white-space: nowrap; }
    #hud-d { left: 140px; } #hud-s { left: 500px; }
    .lyr { position: absolute; left: 140px; top: 446px; width: 740px; text-align: center; font-family: "Nunito"; font-weight: 900; font-size: 34px;
      letter-spacing: .2em; color: #fff; opacity: 0; -webkit-text-stroke: 8px rgba(16,12,20,.8); paint-order: stroke fill; }
    #s2-hot { position: absolute; left: 560px; top: 520px; padding: 14px 30px; border-radius: 20px; background: #d63031; color: #fff; font-size: 64px;
      transform: rotate(-6deg); opacity: 0; box-shadow: 0 10px 0 #8e1f20; }'''
s2.html = ('    <div id="s2-hud"><div class="hud" id="hud-d"><div class="k" id="hud-dk">DEPTH</div><div class="v" id="hud-dv">0 km</div></div>'
           '<div class="hud" id="hud-s"><div class="k">SPEED</div><div class="v" id="hud-sv">0 km/h</div></div>'
           + ''.join(f'<div class="lyr" id="lyr{i}">{n}</div>' for i, (_, n) in enumerate(labels)) +
           '<div id="s2-hot">5,000°C</div></div>')
s2.js_extra = [f'''      const TA = {TA}, TC = {TC}, TB = {TB};
      const uAt = (t) => {{ t = Math.min(Math.max(t, TA), TB); return t < TC ? .5 * (t - TA) / (TC - TA) : .5 + .5 * (t - TC) / (TB - TC); }};
      const df = (t) => {{ const u = uAt(t); return .75 * (1 - Math.cos(Math.PI * u)) / 2 + .25 * u; }};
      const dv = document.getElementById("hud-dv"), dk = document.getElementById("hud-dk"), sv = document.getElementById("hud-sv"), clk = {{ v: 0 }};
      const n = (x) => Math.round(x).toLocaleString("en-US");
      tl.fromTo(clk, {{ v: 0 }}, {{ v: {TB - TA}, duration: {TB - TA}, ease: "none", immediateRender: false, onUpdate: () => {{
        const T = TA + clk.v, f = df(T), km = f * 12742, sp = (df(T + .05) - df(T - .05)) / .1;
        const peak = (df(TC + .05) - df(TC - .05)) / .1;
        dk.textContent = km < 6371 ? "DEPTH" : "TO SURFACE"; dv.textContent = n(km < 6371 ? km : 12742 - km) + " km";
        sv.textContent = n(Math.round(28000 * sp / peak / 100) * 100) + " km/h"; }} }}, 0);
      tl.fromTo("#s2-hot", {{ opacity: 0, scale: 2.2 }}, {{ opacity: 1, scale: 1, duration: .25, ease: "back.out(2)", immediateRender: false }}, {s2.t(8.3)});
      tl.to("#s2-hot", {{ opacity: 0, duration: .2 }}, {s2.t(9.6)});''']
for i, (a, name) in enumerate(labels):
    b = labels[i + 1][0] if i + 1 < len(labels) else TB
    s2.raw(s2.t(a), f'tl.fromTo("#lyr{i}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:.2,immediateRender:false}},{s2.t(a):.3f});'
                    f'tl.to("#lyr{i}",{{opacity:0,duration:.15}},{max(s2.t(b) - .15, s2.t(a) + .2):.3f});')
# put Maya inside the shake layer
_svg = maya2.svg
maya2.svg = lambda: f'<g id="s2-shake">{_svg()}</g>'
scenes['s2'] = s2

# S3: the globe, a stopwatch counts the fall
s3 = Scene('s3', TB, GLOBE_END)
s3.css = '''
    #s3-clock { position: absolute; left: 0; width: 1080px; top: 330px; text-align: center; color: #fff; font-size: 130px; }
    #s3-k { position: absolute; left: 0; width: 1080px; top: 300px; text-align: center; font-family: "Nunito"; font-weight: 900; font-size: 34px; letter-spacing: .2em; color: #ffd43b; }'''
s3.html = '    <div id="s3-k">FALL TIME</div><div id="s3-clock">00:00</div>'
s3.js_extra = [f'''      const ck = document.getElementById("s3-clock"), m = {{ v: 0 }};
      tl.fromTo(m, {{ v: 0 }}, {{ v: 42 * 60, duration: {GLOBE_END - TB - .3:.2f}, ease: "power1.inOut", immediateRender: false,
        onUpdate: () => {{ const s = Math.round(m.v); ck.textContent = String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0"); }} }}, 0);
      tl.fromTo("#s3-clock", {{ scale: 1 }}, {{ scale: 1.18, color: "#ffd43b", duration: .15, yoyo: true, repeat: 1, immediateRender: false }}, {GLOBE_END - TB - .3:.2f});''']
scenes['s3'] = s3

# S4: pops out on the far side at night; the guy with the ice cream does not grab her
HOLE_Y = 1420   # screen line of the hole's far rim, calibrated against world.html camera B
s4 = Scene('s4', GLOBE_END, TOTAL)
s4.back = f'<defs><clipPath id="s4-clip"><rect x="0" y="0" width="1080" height="{HOLE_Y}"/></clipPath></defs>'
maya4 = s4.char('maya', 540, 2350, .72)
_svg4 = maya4.svg
maya4.svg = lambda: f'<g clip-path="url(#s4-clip)">{_svg4()}</g>'
leo = s4.char('leo', 790, 1620, .55, propL='icecream')
maya4.rl('L', 0, .01, -180, -760, elbow=-1)
maya4.rl('R', 0, .01, 180, -760, elbow=1)
maya4.face(0, 'flat')
leo.rl('L', 0, .01, -60, -560, elbow=-1)
leo.face(0, 'smile')
leo.look(0, -4)
t = s4.t
s4.P(maya4.id, t(19.65), 1.3, dict(ty=1500), 'power2.out')      # rises, slowing to a stop
maya4.face(t(20.3), 'grin')
leo.face(t(20.4), 'o')
leo.look(t(20.4), -12)
maya4.look(t(21.1), 12)
maya4.rl('L', t(21.1), .35, -260, -560, elbow=-1)
maya4.rl('R', t(21.2), .4, 330, -520, elbow=1, ease='back.out(2)')   # reaches for him
maya4.face(t(21.3), 'smile')
maya4.blink(t(21.9))
leo.blink(t(22.2))
leo.rl('R', t(22.5), .3, 150, -640, elbow=1)                          # shrug
leo.rl('L', t(22.5), .3, -130, -640, elbow=-1)
leo.face(t(22.85), 'flat', brows=(10, -10, -10))
leo.tilt(t(22.5), .3, 8)
maya4.face(t(23.4), 'o')
maya4.rl('L', t(23.45), .2, -220, -780, elbow=-1)
maya4.rl('R', t(23.45), .2, 220, -780, elbow=1)
s4.P(maya4.id, t(23.55), .7, dict(ty=2500), 'power2.in')             # and back in she goes
leo.tilt(t(24.0), .3, -6)
leo.look(t(24.0), -16)
leo.face(t(24.35), 'o')
leo.rl('L', t(24.6), .35, -60, -560, elbow=-1)
leo.rl('R', t(24.6), .35, 70, -230, elbow=1)
leo.face(t(24.8), 'smile')
s4.P(leo.id, t(24.9), .6, dict(ty=2700, sx=.4, sy=.4), 'power2.in')
s4.O(f'#{leo.id}', t(25.25), .25, 1, 0)  # camera rises over the hole
s4.css = '''
    #s4-cta { position: absolute; left: 150px; top: 330px; width: 780px; text-align: center; color: #fff; font-size: 60px; line-height: 1.15; opacity: 0;
      -webkit-text-stroke: 12px #1a1420; paint-order: stroke fill; }
    #s4-cta b { color: #ffd43b; font-weight: inherit; }'''
s4.html = '    <div id="s4-cta">FOLLOW FOR MORE<br/><b>"WHAT IF"</b></div>'
s4.js_extra = [f'      tl.fromTo("#s4-cta",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2)",immediateRender:false}},{t(24.9)});']
scenes['s4'] = s4

# ---------------------------------------------------------------- captions
cap_css = '''
    #root { position: absolute; inset: 0; }
    .cap { position: absolute; left: 0; width: 1080px; top: 1120px; text-align: center; font-family: "Archivo Black"; font-size: 62px; line-height: 1.1;
      color: #fff; opacity: 0; white-space: nowrap; -webkit-text-stroke: 12px #1a1420; paint-order: stroke fill; }
    .cap b { color: #ffd43b; font-weight: inherit; }'''
cap_html, cap_js = '', ''
for i, (a, b, txt) in enumerate(CAPS):
    cap_html += f'    <div class="cap" id="cap{i}">{txt}</div>\n'
    if a == 0:
        cap_js += f'      tl.set("#cap{i}", {{ opacity: 1 }}, 0);\n'   # frame 0 is the thumbnail: the hook is already on screen
    else:
        cap_js += f'      tl.fromTo("#cap{i}", {{ opacity: 0, scale: .86 }}, {{ opacity: 1, scale: 1, duration: .12, ease: "back.out(2)", immediateRender: false }}, {a});\n'
    cap_js += (f'      tl.to("#cap{i}", {{ opacity: 0, duration: .08, ease: "power2.in" }}, {b - .08:.3f});\n'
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
sfx = [('whoosh', 2.6, .57, .35), ('whoosh-short', 3.25, .57, .35), ('whoosh-short', 6.3, .57, .25), ('pop', 8.3, .4, .4),
       ('whoosh', 9.75, .57, .3), ('impact-bass-1', 11.75, 2.0, .35), ('whoosh-short', 14.45, .57, .3), ('whoosh', 17.85, .57, .3),
       ('ding', 19.2, .55, .4), ('whoosh-short', 19.6, .57, .3), ('pop', 20.3, .4, .3), ('whoosh', 23.55, .57, .35),
       ('impact-bass-1', 25.1, 1.9, .3)]
ext = {'pop': 'wav', 'ding': 'wav'}
audio = ''
for i, (s, b) in enumerate(zip(VO, VO_LEN)):
    audio += f'      <audio id="vo{i + 1}" class="clip" src="assets/voice/l{i + 1}.wav" data-start="{s}" data-duration="{b}" data-volume="1.3" data-track-index="4"></audio>\n'
for i, (name, at, dur, vol) in enumerate(sfx):
    audio += f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{name}.{ext.get(name, "mp3")}" data-start="{at}" data-duration="{dur}" data-volume="{vol}" data-track-index="{2 + i % 2}"></audio>\n'
audio += f'      <audio id="music" class="clip" src="assets/music/bgm-sneaky-snitch.mp3" data-start="0" data-duration="{TOTAL}" data-volume="0.16" data-track-index="5"></audio>\n'
hosts = (f'      <div id="world" class="clip" data-composition-id="world" data-composition-src="compositions/world.html" data-start="0" data-duration="{TOTAL}" '
         f'data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>\n')
hosts += ''.join(f'      <div id="{id}" class="clip" data-composition-id="{id}" data-composition-src="compositions/{id}.html" data-start="{a}" data-duration="{round(b - a, 3)}" '
                 f'data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>\n' for id, a, b in SCENES)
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
for id, sc in scenes.items():
    open(f'compositions/{id}.html', 'w').write(sc.render())
open('compositions/world.html', 'w').write(world)
open('compositions/captions.html', 'w').write(captions)
open('index.html', 'w').write(index)
print('built', len(scenes), 'scenes; layers', labels)

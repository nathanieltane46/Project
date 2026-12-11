(function () {
  // Night village, frozen lake and badger den in Three.js. Every moving value is a pure function of t and periodic over
  // TOTAL seconds, so frame 1350 matches frame 1. Render: scene -> half-float target -> DOF / grade / grain / vignette pass.
  const W = 1080, H = 1920, TOTAL = %TOTAL%, TAU = Math.PI * 2;
  const P = (n) => TAU * n / TOTAL;                               // angular frequency with n whole cycles per loop
  const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  function rng(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const ease = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
  const seg = (t, a, b) => ease((t - a) / (b - a));
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const C = (h) => new THREE.Color(h);

  // ---------- textures (procedural, seeded)
  function canvasTex(w, h, draw, repeat) { const cv = document.createElement("canvas"); cv.width = w; cv.height = h; draw(cv.getContext("2d"), w, h);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; if (repeat) t.repeat.set(repeat[0], repeat[1]); return t; }
  function furTex(base, seed) { return canvasTex(256, 256, (g, w, h) => { const r = rng(seed); g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const x = r() * w, y = r() * h, l = 4 + r() * 9, a = (r() - .5) * .5, s = r();
      g.strokeStyle = s < .5 ? "rgba(0,0,0,.16)" : "rgba(255,255,255,.13)"; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.sin(a) * l, y + Math.cos(a) * l); g.stroke(); } }); }
  const woodTex = canvasTex(256, 256, (g, w, h) => { const r = rng(3); for (let x = 0; x < w; x += 32) {
      const v = 70 + r() * 40; g.fillStyle = `rgb(${v},${v * .72 | 0},${v * .52 | 0})`; g.fillRect(x, 0, 32, h);
      for (let k = 0; k < 40; k++) { g.fillStyle = `rgba(0,0,0,${r() * .18})`; g.fillRect(x + r() * 32, r() * h, 1 + r() * 2, 10 + r() * 50); }
      g.fillStyle = "rgba(0,0,0,.45)"; g.fillRect(x, 0, 2, h); } }, [2, 1]);
  const snowTex = canvasTex(256, 256, (g, w, h) => { const r = rng(5); g.fillStyle = "#c9d6e6"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1800; i++) { g.fillStyle = `rgba(${r() < .5 ? "255,255,255" : "120,140,170"},${r() * .25})`; g.beginPath(); g.arc(r() * w, r() * h, 1 + r() * 3, 0, TAU); g.fill(); } }, [60, 60]);
  const iceTex = canvasTex(512, 512, (g, w, h) => { const r = rng(9); g.fillStyle = "#6f97ab"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(220,240,255,.35)"; for (let i = 0; i < 40; i++) { let x = r() * w, y = r() * h; g.lineWidth = .5 + r() * 1.5; g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < 6; k++) { x += (r() - .5) * 80; y += (r() - .5) * 80; g.lineTo(x, y); } g.stroke(); } }, [3, 3]);
  const quiltTex = canvasTex(256, 256, (g, w, h) => { const r = rng(11), cols = ["#7a3b2e", "#2e4a6b", "#8a6a2e", "#3e5a3a", "#6b4a6b", "#9a7a5a"];
    for (let y = 0; y < h; y += 42) for (let x = 0; x < w; x += 42) { g.fillStyle = cols[(r() * cols.length) | 0]; g.fillRect(x, y, 42, 42);
      g.strokeStyle = "rgba(240,220,180,.5)"; g.setLineDash([4, 4]); g.strokeRect(x + 3, y + 3, 36, 36); } });
  const crackTex = canvasTex(128, 128, (g, w, h) => { g.fillStyle = "#fff"; g.fillRect(0, 0, w, h); g.strokeStyle = "#2a1a0a"; g.lineWidth = 3;
    g.beginPath(); g.moveTo(20, 10); g.lineTo(50, 50); g.lineTo(40, 80); g.lineTo(70, 120); g.moveTo(50, 50); g.lineTo(90, 60); g.stroke(); });
  const earthTex = canvasTex(256, 256, (g, w, h) => { const r = rng(13); g.fillStyle = "#4a3222"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${r() < .5 ? "20,10,5" : "120,85,55"},${r() * .3})`; g.fillRect(r() * w, r() * h, 2 + r() * 8, 2 + r() * 5); }
    g.strokeStyle = "rgba(90,60,35,.8)"; for (let i = 0; i < 14; i++) { g.lineWidth = 2 + r() * 4; g.beginPath(); let x = r() * w, y = 0; g.moveTo(x, y);
      for (let k = 0; k < 8; k++) { x += (r() - .5) * 40; y += 32; g.lineTo(x, y); } g.stroke(); } }, [4, 2]);
  const softDot = canvasTex(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });

  // ---------- materials
  const fur = (c, seed) => new THREE.MeshPhysicalMaterial({ color: "#ffffff", map: furTex(c, seed), bumpMap: furTex("#808080", seed + 1), bumpScale: 1.2, roughness: .9, sheen: .8, sheenColor: C("#9fc6ff"), sheenRoughness: .5 });
  const mat = (c, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: .7 }, o));
  const brass = mat("#b08a3e", { metalness: .85, roughness: .38 });
  const eyeMat = (c) => new THREE.MeshPhysicalMaterial({ color: c, roughness: .08, clearcoat: 1, clearcoatRoughness: .05 });
  const glow = (c, i = 3) => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: i, roughness: .4 });
  const blob = (sx, sy, sz, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 24), m); o.scale.set(sx, sy, sz); o.position.set(x, y, z); return o; };
  const cyl = (rt, rb, h, m, seg = 24) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);
  const cone = (r, h, m, seg = 20) => new THREE.Mesh(new THREE.ConeGeometry(r, h, seg), m);
  const shadowMat = new THREE.MeshBasicMaterial({ map: softDot, color: "#000814", transparent: true, opacity: .55, depthWrite: false });
  const contact = (r) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), shadowMat); m.rotation.x = -Math.PI / 2; m.position.y = .012; return m; };

  // ---------- lantern
  function lantern(size, cracked) { const g = new THREE.Group(), glass = glow("#ffb347", 2.2);
    if (cracked) { glass.emissiveMap = crackTex; glass.map = crackTex; }
    const body = cyl(size, size, size * 2.1, glass, cracked ? 6 : 16); g.add(body);
    const top = cyl(size * .55, size * 1.15, size * .5, brass, cracked ? 6 : 16); top.position.y = size * 1.3; g.add(top);
    const bot = cyl(size * 1.15, size * 1.05, size * .3, brass, cracked ? 6 : 16); bot.position.y = -size * 1.18; g.add(bot);
    for (let k = 0; k < (cracked ? 6 : 4); k++) { const a = k / (cracked ? 6 : 4) * TAU, bar = cyl(size * .07, size * .07, size * 2.1, brass, 6);
      bar.position.set(Math.cos(a) * size * 1.02, 0, Math.sin(a) * size * 1.02); g.add(bar); }
    const ring = new THREE.Mesh(new THREE.TorusGeometry(size * .6, size * .09, 8, 24), brass); ring.position.y = size * 1.85; g.add(ring);
    const flame = blob(size * .28, size * .55, size * .28, glow("#ffe2a0", 6)); flame.userData.sy = size * .55; g.add(flame);
    const light = new THREE.PointLight(0xffa64a, 1, 9, 2); g.add(light);
    g.userData = { glass, flame, light }; return g; }

  // ---------- characters (built facing +z, feet at y=0)
  function makeFox() { const f = new THREE.Group(), o = fur("#c2551d", 21), white = fur("#efe6da", 23), dark = mat("#20140f", { roughness: .9 });
    const body = new THREE.Group(); f.add(body);
    body.add(blob(.17, .16, .3, o, 0, .29, 0)); body.add(blob(.12, .13, .11, white, 0, .3, .2));
    const legs = []; for (const [x, z] of [[-.08, .17], [.08, .17], [-.08, -.17], [.08, -.17]]) { const l = new THREE.Group(); l.position.set(x, .22, z);
      const m = cyl(.033, .028, .22, dark, 10); m.position.y = -.11; l.add(m); body.add(l); legs.push(l); }
    const tail = new THREE.Group(); tail.position.set(0, .3, -.27); body.add(tail);
    const tb = blob(.075, .075, .26, o, 0, .02, -.2); tail.add(tb); tail.add(blob(.05, .05, .07, white, 0, .03, -.44)); tail.rotation.x = .45;
    const scarf = new THREE.Mesh(new THREE.TorusGeometry(.105, .04, 12, 32), new THREE.MeshPhysicalMaterial({ color: "#2a6a40", roughness: .95, sheen: 1, sheenColor: C("#6fb08a"), bumpMap: furTex("#808080", 31), bumpScale: 2 }));
    scarf.position.set(0, .4, .22); scarf.rotation.x = Math.PI / 2 - .5; body.add(scarf);
    const tailEnd = new THREE.Mesh(new THREE.BoxGeometry(.06, .16, .02), scarf.material); tailEnd.position.set(.07, .31, .29); tailEnd.rotation.z = .25; body.add(tailEnd);
    const head = new THREE.Group(); head.position.set(0, .45, .28); body.add(head);
    head.add(blob(.13, .12, .13, o)); head.add(blob(.11, .07, .1, white, 0, -.045, .05));
    head.add(blob(.06, .05, .12, o, 0, -.02, .14)); head.add(blob(.05, .035, .1, white, 0, -.05, .15));
    head.add(blob(.022, .02, .02, eyeMat("#0b0806"), 0, -.005, .255));
    const eyes = []; for (const x of [-.055, .055]) { const e = new THREE.Group(); e.position.set(x, .03, .1); head.add(e);
      e.add(blob(.026, .026, .02, eyeMat("#d8901c"))); e.add(blob(.013, .016, .012, eyeMat("#050302"), 0, 0, .014));
      e.add(blob(.005, .005, .004, glow("#ffffff", 2), .007, .008, .022)); eyes.push(e); }
    const ears = []; for (const s of [-1, 1]) { const e = new THREE.Group(); e.position.set(.07 * s, .1, -.01); e.rotation.z = -.32 * s; head.add(e);
      const outer = cone(.05, .13, o, 12); outer.position.y = .065; e.add(outer); const tip = cone(.022, .045, dark, 10); tip.position.y = .115; e.add(tip);
      const inner = cone(.03, .08, mat("#3a1a12"), 10); inner.position.set(0, .055, .022); e.add(inner); ears.push(e); }
    const lamp = lantern(.035, false); lamp.position.set(0, -.13, .2); head.add(lamp);
    const handle = new THREE.Mesh(new THREE.TorusGeometry(.03, .005, 6, 16, Math.PI), brass); handle.position.set(0, -.07, .2); handle.rotation.z = Math.PI; head.add(handle);
    f.add(contact(.32));
    f.userData = { body, head, legs, tail, eyes, ears, lamp }; return f; }

  function makeOwl() { const g = new THREE.Group(), feath = fur("#caa06c", 41), face = fur("#f1e7d8", 43);
    g.add(blob(.24, .31, .21, feath, 0, .3, 0));
    const head = new THREE.Group(); head.position.set(0, .63, .02); g.add(head);
    head.add(blob(.21, .19, .18, feath)); head.add(blob(.17, .16, .06, face, 0, -.01, .13));
    for (const x of [-.065, .065]) { head.add(blob(.032, .036, .02, eyeMat("#090605"), x, .02, .175)); head.add(blob(.007, .007, .004, glow("#fff", 2), x + .01, .033, .19));
      const rim = new THREE.Mesh(new THREE.TorusGeometry(.05, .006, 8, 24), brass); rim.position.set(x, .02, .2); head.add(rim);
      const lens = new THREE.Mesh(new THREE.CircleGeometry(.048, 20), new THREE.MeshPhysicalMaterial({ color: "#ffffff", transparent: true, opacity: .15, roughness: 0 })); lens.position.set(x, .02, .2); head.add(lens); }
    const bridge = cyl(.004, .004, .03, brass, 6); bridge.rotation.z = Math.PI / 2; bridge.position.set(0, .03, .205); head.add(bridge);
    const beak = blob(.02, .03, .02, mat("#d9b27a"), 0, -.04, .19); head.add(beak);
    const jaw = new THREE.Group(); jaw.position.set(0, -.06, .185); head.add(jaw); jaw.add(blob(.016, .012, .016, mat("#b58a54"), 0, -.008, 0));
    for (const s of [-1, 1]) { const w = blob(.09, .24, .16, feath, .2 * s, .32, -.02); w.rotation.z = .2 * s; g.add(w); }
    const candle = new THREE.Group(); candle.position.set(.2, .42, .16); g.add(candle);
    const wax = cyl(.025, .025, .14, mat("#efe8d6", { roughness: .5 })); candle.add(wax);
    const fl = blob(.014, .03, .014, glow("#ffd27a", 8), 0, .1, 0); candle.add(fl);
    const cl = new THREE.PointLight(0xffaa55, 1.6, 4, 2); cl.position.y = .12; candle.add(cl);
    g.userData = { head, jaw, flame: fl, light: cl }; return g; }

  function makeBadger(cub) { const g = new THREE.Group(), grey = fur("#76716c", cub ? 61 : 51), white = fur("#ece7e0", 53), black = fur("#1c1a19", 55);
    const s = cub ? .45 : 1;
    const body = new THREE.Group(); body.scale.setScalar(s); g.add(body);
    body.add(blob(.3, .42, .27, grey, 0, .45, 0));
    if (!cub) { const coat = blob(.33, .36, .3, new THREE.MeshPhysicalMaterial({ color: "#4a2a26", roughness: .95, sheen: .6, sheenColor: C("#8a6a5a"), bumpMap: furTex("#808080", 57), bumpScale: 2 }), 0, .5, -.01); body.add(coat);
      for (let k = 0; k < 9; k++) { const a = -1.2 + k * .3, th = new THREE.Mesh(new THREE.BoxGeometry(.012, .07, .012), coat.material); th.position.set(Math.sin(a) * .3, .17 + (k % 3) * .015, Math.cos(a) * .27); th.rotation.z = (k % 2 ? .3 : -.2); body.add(th); } }
    const head = new THREE.Group(); head.position.set(0, .95, .06); body.add(head);
    head.add(blob(.17, .15, .19, white)); for (const x of [-.07, .07]) head.add(blob(.05, .085, .19, black, x, .03, .01));
    head.add(blob(.07, .055, .1, white, 0, -.04, .16)); head.add(blob(.03, .022, .02, eyeMat("#111"), 0, -.03, .26));
    for (const x of [-.07, .07]) { head.add(blob(.018, .02, .014, eyeMat("#050505"), x, .02, .17)); head.add(blob(.005, .005, .004, glow("#fff", 2), x + .006, .028, .182)); }
    for (const x of [-.13, .13]) head.add(blob(.04, .035, .03, black, x, .1, -.04));
    const arms = []; for (const sx of [-1, 1]) { const a = new THREE.Group(); a.position.set(.22 * sx, .72, .08); body.add(a);
      const m = blob(.07, .2, .07, grey, 0, -.16, 0); a.add(m); a.rotation.x = -.3; arms.push(a); }
    for (const sx of [-1, 1]) body.add(blob(.1, .08, .14, black, .15 * sx, .06, .1));
    let crown = null, lamp = null;
    if (!cub) { crown = new THREE.Group(); crown.position.set(.02, .14, -.02); crown.rotation.set(-.1, 0, .28); head.add(crown);
      const gold = mat("#a8862e", { metalness: .9, roughness: .5 }), band = cyl(.1, .095, .06, gold, 32); band.material.side = THREE.DoubleSide; crown.add(band);
      for (let k = 0; k < 6; k++) { const a = k / 6 * TAU, pt = cone(.022, .07, gold, 8); pt.position.set(Math.cos(a) * .097, .06, Math.sin(a) * .097); crown.add(pt); }
      crown.add(blob(.016, .016, .01, mat("#7a1622", { roughness: .2, metalness: .2 }), 0, 0, .1));
      lamp = lantern(.07, true); lamp.position.set(0, .62, .36); body.add(lamp); }
    g.add(contact(.45 * s));
    g.userData = { body, head, arms, crown, lamp }; return g; }

  // ---------- the village set
  const sV = new THREE.Scene(); sV.fog = new THREE.FogExp2(0x16263b, .035);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(280, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { gold: { value: 0 } },
    vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }",
    fragmentShader: "uniform float gold; varying vec3 vP; void main(){ float h = clamp(vP.y*1.6+.15,0.,1.);" +
      "vec3 night = mix(vec3(.05,.12,.17), vec3(.012,.025,.07), h); vec3 g = mix(vec3(.95,.62,.26), vec3(.32,.2,.22), h);" +
      "gl_FragColor = vec4(mix(night, g, gold), 1.); }" }));
  sV.add(sky);
  const moonPos = V(-110, 120, -170);
  const moon = blob(9, 9, 9, new THREE.MeshBasicMaterial({ color: "#dfe9ff", fog: false })); moon.position.copy(moonPos); sV.add(moon);
  const moonHalo = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDot, color: "#7fa6d6", transparent: true, opacity: .55, fog: false, depthWrite: false })); moonHalo.scale.setScalar(70); moonHalo.position.copy(moonPos); sV.add(moonHalo);
  const hemi = new THREE.HemisphereLight(0x5f84b0, 0x0a1222, .9); sV.add(hemi);
  const moonLight = new THREE.DirectionalLight(0xa9c2ff, 1.4); moonLight.position.copy(moonPos); sV.add(moonLight);
  const rim = new THREE.DirectionalLight(0x8fd8ff, .9); sV.add(rim); sV.add(rim.target);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ color: "#ffffff", map: snowTex, bumpMap: snowTex, bumpScale: 1.5, roughness: .55 }));
  ground.rotation.x = -Math.PI / 2; ground.position.z = -50; sV.add(ground);
  // the frozen lake
  const lakeC = V(0, 0, -82);
  const ice = new THREE.Mesh(new THREE.CircleGeometry(22, 64), new THREE.MeshStandardMaterial({ color: "#ffffff", map: iceTex, roughness: .12, metalness: .25 }));
  ice.rotation.x = -Math.PI / 2; ice.position.set(lakeC.x, .02, lakeC.z); sV.add(ice);
  // houses
  const houses = [], owlRoom = {};
  function house(x, z, side, lit) { const g = new THREE.Group(), w = 4.6, d = 5.4, h = 3.2, woodM = mat("#ffffff", { map: woodTex, bumpMap: woodTex, bumpScale: 2, roughness: .95 });
    g.position.set(x, 0, z); g.rotation.y = side > 0 ? Math.PI / 2 : -Math.PI / 2; sV.add(g);
    // local: front faces +z (toward the street)
    const wall = (ww, hh, dd, px, py, pz) => { const m = new THREE.Mesh(new THREE.BoxGeometry(ww, hh, dd), woodM); m.position.set(px, py, pz); g.add(m); };
    wall(.2, h, d, -w / 2, h / 2, 0); wall(.2, h, d, w / 2, h / 2, 0); wall(w, h, .2, 0, h / 2, -d / 2);
    const wx = .9, wy = 1.25, ww = 1.3, wh = 1.05;   // window opening in the front wall
    wall(w, wy - wh / 2, .2, 0, (wy - wh / 2) / 2, d / 2); wall(w, h - wy - wh / 2, .2, 0, h - (h - wy - wh / 2) / 2, d / 2);
    wall(w / 2 + wx - ww / 2, wh, .2, (-w / 2 + wx - ww / 2) / 2, wy, d / 2); wall(w / 2 - wx - ww / 2, wh, .2, (w / 2 + wx + ww / 2) / 2, wy, d / 2);
    const door = new THREE.Mesh(new THREE.BoxGeometry(.9, 1.9, .06), mat("#3a2618", { roughness: .9 })); door.position.set(-1.1, .95, d / 2 + .1); g.add(door);
    const frame = new THREE.Group(), fm = mat("#2a1a10"); frame.material = fm; frame.position.set(wx, wy, d / 2 + .06);  // four bars, open in the middle
    for (const [bw, bh, bx, by] of [[ww + .16, .08, 0, (wh + .08) / 2], [ww + .16, .08, 0, -(wh + .08) / 2], [.08, wh, (ww + .08) / 2, 0], [.08, wh, -(ww + .08) / 2, 0]]) {
      const bar = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, .08), fm); bar.position.set(bx, by, 0); frame.add(bar); }
    const hole = new THREE.Mesh(new THREE.BoxGeometry(ww, wh, .2), mat("#000")); hole.visible = false; g.add(frame);
    const cross = new THREE.Mesh(new THREE.BoxGeometry(.06, wh, .1), frame.material); cross.position.set(wx, wy, d / 2 + .1); g.add(cross);
    const cross2 = new THREE.Mesh(new THREE.BoxGeometry(ww, .06, .1), frame.material); cross2.position.set(wx, wy, d / 2 + .1); g.add(cross2);
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(ww, wh), lit ? new THREE.MeshStandardMaterial({ color: "#ffcc88", emissive: "#ffa24a", emissiveIntensity: .25, transparent: true, opacity: .18 })
      : new THREE.MeshStandardMaterial({ color: "#0a1422", roughness: .1, metalness: .6 })); glass.position.set(wx, wy, d / 2 + .02); g.add(glass);
    // interior
    const room = new THREE.Mesh(new THREE.BoxGeometry(w - .3, h - .1, d - .3), mat(lit ? "#7a4e2e" : "#05080d", { side: THREE.BackSide, roughness: 1 })); room.position.y = h / 2; g.add(room);
    // roof
    const sh = new THREE.Shape(); sh.moveTo(-w / 2 - .4, 0); sh.lineTo(0, 1.9); sh.lineTo(w / 2 + .4, 0); sh.lineTo(-w / 2 - .4, 0);
    const roof = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: d + .6, bevelEnabled: false }), mat("#3a2a22", { roughness: .9 })); roof.position.set(0, h, -d / 2 - .3); g.add(roof);
    const snowM = mat("#eef4ff", { roughness: .6, map: snowTex });
    for (const s of [-1, 1]) { const slab = new THREE.Mesh(new THREE.BoxGeometry(Math.hypot(w / 2 + .4, 1.9) + .1, .16, d + .7), snowM);
      slab.position.set(s * (w / 4 + .2), h + .98, 0); slab.rotation.z = -s * Math.atan2(1.9, w / 2 + .4); g.add(slab); }
    const chim = new THREE.Mesh(new THREE.BoxGeometry(.5, 1.2, .5), mat("#4a3a34", { roughness: 1 })); chim.position.set(1.1, h + 1.4, -1); g.add(chim);
    if (lit) { const wl = new THREE.PointLight(0xffa04a, 5, 10, 2); wl.position.set(wx, wy, d / 2 + .8); g.add(wl);
      const inner = new THREE.PointLight(0xffb060, 6, 6, 2); inner.position.set(wx, wy + .2, d / 2 - 1); g.add(inner);
      Object.assign(owlRoom, { g, wx, wy, d, wl, inner }); }
    houses.push(g); return g; }
  const OWL_Z = -6;
  for (const z of [10, 2, -6, -14, -22]) { house(-7, z, 1, z === OWL_Z); house(7, z + 3, -1, false); }
  const owl = makeOwl(); owlRoom.g.add(owl); owl.position.set(owlRoom.wx - .3, .55, owlRoom.d / 2 - .55);
  const sill = new THREE.Mesh(new THREE.BoxGeometry(1.5, .08, .3), mat("#2a1a10")); sill.position.set(owlRoom.wx, .69, owlRoom.d / 2 - .05); owlRoom.g.add(sill);
  // pines
  const r1 = rng(71), needles = mat("#173226", { roughness: .95 }), snowCap = mat("#dfe8f5", { roughness: .7 });
  function pine(x, z, s) { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); sV.add(g);
    const tr = cyl(.15, .22, 1.2, mat("#2a1c14")); tr.position.y = .6; g.add(tr);
    for (let k = 0; k < 4; k++) { const c = cone(1.5 - k * .3, 1.7, needles, 10); c.position.y = 1.4 + k * .95; g.add(c);
      const cap = cone(1.2 - k * .27, .6, snowCap, 10); cap.position.y = 1.85 + k * .95; g.add(cap); } }
  for (let i = 0; i < 140; i++) { const a = r1() * TAU, d = r1(); let x, z;
    if (i < 60) { x = (r1() < .5 ? -1 : 1) * (14 + r1() * 25); z = 25 - r1() * 60; }        // village edges
    else { x = (r1() - .5) * 90; z = -38 - r1() * 20; if (Math.abs(x - Math.sin(z * .15) * 2) < 3) continue; } // belt between village and lake
    pine(x, z, .9 + r1() * 1.1); }
  for (let i = 0; i < 40; i++) { const a = i / 40 * TAU + r1() * .1, d = 26 + r1() * 12; pine(lakeC.x + Math.cos(a) * d, lakeC.z + Math.sin(a) * d, 1 + r1()); }
  // footprints from the village to the lake
  const fpMat = new THREE.MeshBasicMaterial({ color: "#3a4e6a", transparent: true, opacity: .55, depthWrite: false });
  const pathX = (z) => Math.sin(z * .15) * 2;
  for (let z = -24; z > -74; z -= .55) { for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.CircleGeometry(.06, 10), fpMat); p.rotation.x = -Math.PI / 2;
    p.position.set(pathX(z) + s * .07, .015, z - (s > 0 ? .27 : 0)); p.scale.set(1, 1.4, 1); sV.add(p); } }
  // ground fog sheets
  const fogs = [], fogMat = new THREE.MeshBasicMaterial({ map: softDot, color: "#7f9cc0", transparent: true, opacity: .16, depthWrite: false });
  { const r = rng(81); for (let i = 0; i < 60; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), fogMat); m.rotation.x = -Math.PI / 2;
      const x = (r() - .5) * 50, z = 20 - r() * 120, s = 8 + r() * 14; m.position.set(x, .25 + r() * .5, z); m.scale.set(s, s * .6, 1); sV.add(m);
      fogs.push({ m, x, z, ph: r() * TAU, n: 1 + (i % 3) }); } }
  // glow under the ice (the badger's lantern seen from far away)
  const iceGlow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: softDot, color: "#ffae5a", transparent: true, opacity: .8, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
  iceGlow.rotation.x = -Math.PI / 2; iceGlow.scale.setScalar(5); sV.add(iceGlow);

  // ---------- the den set
  const sD = new THREE.Scene(); sD.fog = new THREE.FogExp2(0x1a0e08, .05); sD.background = C("#0c0604");
  sD.add(new THREE.HemisphereLight(0x6a5a78, 0x2a1a0e, 1.1));
  const dome = new THREE.Mesh(new THREE.SphereGeometry(4.5, 48, 24, 0, TAU, 0, Math.PI / 2), mat("#ffffff", { map: earthTex, bumpMap: earthTex, bumpScale: 3, side: THREE.BackSide, roughness: 1 })); sD.add(dome);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(4.5, 48), mat("#3a2618", { roughness: 1, map: earthTex })); floor.rotation.x = -Math.PI / 2; sD.add(floor);
  const bed = new THREE.Mesh(new THREE.BoxGeometry(1.5, .3, .9), mat("#8a6a3a", { roughness: 1 })); bed.position.set(-1.4, .15, -1.3); sD.add(bed);
  const cub = makeBadger(true); cub.position.set(-1.45, .2, -1.45); cub.rotation.y = .5; sD.add(cub);
  const quilt = new THREE.Mesh(new THREE.BoxGeometry(1.35, .2, .75), mat("#ffffff", { map: quiltTex, roughness: 1 })); quilt.position.set(-1.35, .38, -1.25); quilt.rotation.z = .04; sD.add(quilt);
  const pillow = blob(.3, .1, .2, mat("#d9cbb0", { roughness: 1 }), -1.9, .38, -1.35); sD.add(pillow);
  const stump = cyl(.32, .38, .45, mat("#5a3a22", { roughness: 1, map: woodTex }), 20); stump.position.set(.1, .225, .8); sD.add(stump);
  const hearth = new THREE.PointLight(0xff7a2a, 2.5, 8, 2); hearth.position.set(1.8, .5, -1.8); sD.add(hearth);
  const breath = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDot, color: "#cfd8e0", transparent: true, opacity: 0, depthWrite: false })); breath.scale.setScalar(.25); sD.add(breath);
  const sparks = []; { const r = rng(91); for (let i = 0; i < 40; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDot, color: "#ffd27a", transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
      s.scale.setScalar(.05); sD.add(s); sparks.push({ s, a: r() * TAU, v: .6 + r() * 1.4, up: .5 + r() * 1.5, t0: 35.6 + r() * 1.5 }); } }

  // ---------- cast placement (the same fox and badger move between sets)
  const fox = makeFox(), badger = makeBadger(false);
  sV.add(fox); sV.add(badger);
  const lampB = badger.userData.lamp;

  // snow follows the camera inside a box; each flake travels whole box-lengths per loop
  const SNOW = 2600, BOX = 16, snowPos = new Float32Array(SNOW * 3), flakes = [];
  { const r = rng(101); for (let i = 0; i < SNOW; i++) flakes.push({ x: r() * BOX, y: r() * BOX, z: r() * BOX, k: 2 + (i % 4), dx: (r() - .5) * .6 }); }
  const snowGeo = new THREE.BufferGeometry(); snowGeo.setAttribute("position", new THREE.BufferAttribute(snowPos, 3));
  const snowPts = new THREE.Points(snowGeo, new THREE.PointsMaterial({ map: softDot, color: "#dfe9ff", size: .05, transparent: true, depthWrite: false, opacity: .9 }));
  const wrap = (v) => ((v % BOX) + BOX) % BOX - BOX / 2;

  // ---------- post: DOF + grade + grain + vignette
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthTexture: new THREE.DepthTexture(W, H) });
  const post = new THREE.ShaderMaterial({ uniforms: { tC: { value: rt.texture }, tD: { value: rt.depthTexture }, near: { value: .05 }, far: { value: 400 },
      focus: { value: 1 }, aperture: { value: 10 }, time: { value: 0 }, res: { value: new THREE.Vector2(W, H) } },
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy,0.,1.); }",
    fragmentShader: `uniform sampler2D tC; uniform sampler2D tD; uniform float near, far, focus, aperture, time; uniform vec2 res; varying vec2 vUv;
      float lin(vec2 uv){ float z = texture2D(tD, uv).x * 2. - 1.; return 2. * near * far / (far + near - z * (far - near)); }
      float coc(vec2 uv){ float d = lin(uv); return clamp(abs(d - focus) / max(d, .001) * aperture, 0., 26.); }
      vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
      float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }
      void main(){
        float c = coc(vUv); vec3 acc = texture2D(tC, vUv).rgb; float wsum = 1.;
        for (int i = 0; i < 28; i++) { float fi = float(i) + .5; float r = sqrt(fi / 28.) * c; float a = fi * 2.39996;
          vec2 o = vec2(cos(a), sin(a)) * r / res; float cs = coc(vUv + o); float w = smoothstep(0., 1., cs - r * .6 + 1.);
          acc += texture2D(tC, vUv + o).rgb * w; wsum += w; }
        vec3 col = acc / wsum;
        col = aces(col * 1.15);
        col = pow(col, vec3(1. / 2.2));
        col = mix(col, col * vec3(.9, 1., 1.08), .35) + vec3(.004, .01, .022);          // cool shadows lift
        float v = smoothstep(1.05, .35, length((vUv - .5) * vec2(1., 1.25)));
        col *= mix(.62, 1., v);
        col += (hash(vUv * res + fract(time * 7.13) * 91.7) - .5) * .035;                  // light film grain
        gl_FragColor = vec4(col, 1.); }` });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), post), postScene = new THREE.Scene(), postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); postScene.add(quad);

  const cam = new THREE.PerspectiveCamera(30, W / H, .05, 400);
  const tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3();
  const lerp = (a, b, k) => a + (b - a) * k, vl = (a, b, k) => a.clone().lerp(b, k);

  // fox poses
  const SPOT_A = V(1.2, 0, 13);
  function poseFox(pos, yaw, headYaw, headPitch, walk, t) { const u = fox.userData; fox.position.copy(pos); fox.rotation.y = yaw;
    u.head.rotation.set(headPitch, headYaw, 0);
    const ph = t * P(60);  // 1.33 steps/s
    u.legs.forEach((l, i) => { l.rotation.x = walk * Math.sin(ph + (i === 0 || i === 3 ? 0 : Math.PI)) * .55; });
    u.body.position.y = walk * Math.abs(Math.sin(ph)) * .02;
    u.tail.rotation.set(.45 + Math.sin(t * P(20)) * .06, Math.sin(t * P(27)) * .12, 0);
    u.ears.forEach((e, i) => { e.rotation.x = 0; });
  }
  const ears = (k) => fox.userData.ears.forEach((e, i) => { e.rotation.x = -.35 * k; e.rotation.z = (i ? .32 : -.32) * (1 + .5 * k); });
  // flicker made of whole-cycle sines: the same at t and t + TOTAL
  const flick = (t, s) => 1 + .12 * Math.sin(t * P(173) + s) + .08 * Math.sin(t * P(311) + 2 * s) + .05 * Math.sin(t * P(457) + s * 3);
  const C0 = { p: V(1.42, .5, 14.45), l: V(1.18, .38, 13.27), fov: 30 }, C1 = { p: V(1.36, .48, 14.15), l: V(1.18, .38, 13.27), fov: 30 };

  function place(scene, obj) { if (obj.parent !== scene) scene.add(obj); }

  function renderAt(t) {
    t = ((t % TOTAL) + TOTAL) % TOTAL;
    let scene = sV, focus = 1, aperture = 10, camP, camL, fov = 30, roll = 0, gold = 0;
    const uf = fox.userData, ub = badger.userData;
    fox.visible = true; badger.visible = false; ears(0); uf.eyes.forEach((e) => e.position.x = Math.sign(e.position.x) * .055);
    ub.body.rotation.set(0, 0, 0); ub.arms.forEach((a) => a.rotation.set(-.3, 0, 0)); lampB.rotation.set(0, 0, 0); lampB.position.set(0, .62, .36);
    let bLamp = .25;                                                              // badger lantern brightness (cracked and dim)
    const foxLampGain = 1;
    if (t < 4 || t >= 40) {                                                         // shots 1 and 8: the fox at the edge of the village
      place(sV, fox); poseFox(SPOT_A, 0, -.75, .05, 0, t);
      uf.eyes.forEach((e) => e.position.x = Math.sign(e.position.x) * .055 - .006);
      if (t < 4) { const k = seg(t, 0, 4); camP = vl(C0.p, C1.p, k); camL = C0.l.clone(); focus = camP.distanceTo(camL); aperture = 14; }
      else { const up = seg(t, 40, 42.8), down = seg(t, 42.8, 44.75);  // lands on C0 and holds, so the last frame equals the first
        gold = seg(t, 40.8, 42.6) * (1 - seg(t, 42.9, 44.6));
        const lampW = uf.lamp.getWorldPosition(tmp).clone();
        const pUp = vl(V(lampW.x + .12, lampW.y + .02, lampW.z + .5), V(2.6, 5.5, 17.5), up), lUp = vl(lampW, V(-6, 14, -30), up);
        camP = vl(pUp, C0.p, down); camL = vl(lUp, C0.l, down); fov = lerp(lerp(26, 44, up), 30, down);
        focus = lerp(lerp(.5, 40, up), C0.p.distanceTo(C0.l), down); aperture = lerp(14, 4, up * (1 - down)) ; }
    } else if (t < 9) {                                                             // shot 2: low wide, crane up
      place(sV, fox); poseFox(SPOT_A, 0, -.75, .05, 0, t); const k = seg(t, 4, 9);
      camP = vl(V(3.2, .35, 24), V(2.2, 8.5, 25), k); camL = vl(V(-.5, 1.6, -8), V(-2, 0, -6), k); fov = 42; focus = 18; aperture = 2.5;
    } else if (t < 15) {                                                            // shot 3: follow through the snow to the lit window
      place(sV, fox); const k = seg(t, 9, 12.6), start = SPOT_A, end = V(-3.3, 0, -4.9);
      const pos = vl(start, end, (t - 9) / 3.6 < 1 ? Math.min(1, (t - 9) / 3.6) : 1);
      const yaw = t < 12.6 ? Math.atan2(end.x - start.x, end.z - start.z) : lerp(Math.atan2(end.x - start.x, end.z - start.z), -Math.PI / 2, seg(t, 12.6, 13.2));
      poseFox(pos, yaw, 0, 0, t < 12.6 ? 1 : 0, t); ears(seg(t, 13.4, 13.7) * (1 - seg(t, 14.4, 14.7)));
      if (t < 12.6) { const off = V(1.6, .95, 2.3); camP = pos.clone().add(off.applyAxisAngle(V(0, 1, 0), yaw)); camL = pos.clone().add(V(0, .4, 0)); fov = 38; focus = camP.distanceTo(camL); aperture = 8; }
      else { const k2 = seg(t, 12.6, 15); camP = vl(V(-.6, 1.25, -5.0), V(-1.3, 1.3, -6.3), k2); camL = vl(V(-3.4, .8, -5.4), V(-4.3, 1.15, -6.9), k2); fov = lerp(42, 34, k2);
        focus = camP.distanceTo(V(-4.3, 1.15, -6.9)) * lerp(.6, 1, k2); aperture = 9; }
    } else if (t < 21) {                                                            // shot 4: overhead, footprints to the lake
      place(sV, fox); place(sV, badger); badger.visible = true; const k = seg(t, 15, 19.5), z = lerp(-26, -76, k), fz = lerp(-30, -72, seg(t, 15, 21));
      poseFox(V(pathX(fz), 0, fz), Math.PI, 0, 0, 1, t);
      badger.position.set(lerp(-3, 0, seg(t, 15, 21)), 0, -80); badger.rotation.y = 0;
      const h = lerp(30, 13, seg(t, 19.2, 21)), cz = t < 19.5 ? z : lerp(-76, lakeC.z + 2, seg(t, 19.5, 21));
      camP = V(pathX(cz), h, cz); camL = V(pathX(cz), 0, cz - .001); fov = 40; focus = h; aperture = 1.5; bLamp = .35;
    } else if (t < 27) {                                                            // shot 5: over the fox's shoulder at the badger; rack to the crown
      place(sV, fox); place(sV, badger); badger.visible = true;
      poseFox(V(0, 0, -73.5), Math.PI, 0, -.05, 0, t); ears(.4);
      badger.position.set(0, 0, -80); badger.rotation.y = 0; ub.head.rotation.set(.05, Math.sin(t * P(9)) * .08, 0);
      const k = seg(t, 22.5, 27), rack = seg(t, 23, 24.4);
      camP = V(.42, .66, -72.5); camL = vl(V(0, .95, -80), V(.02, 1.13, -79.97), k); fov = lerp(36, 12, k);
      focus = lerp(1.2, camP.distanceTo(V(0, 1.12, -80)), rack); aperture = lerp(12, 26, k); bLamp = .3;
    } else if (t < 30) {                                                            // shot 6a: the cracked lantern, hard light
      place(sV, badger); badger.visible = true; fox.visible = false; badger.position.set(0, 0, -80); badger.rotation.y = 0;
      const lw = lampB.getWorldPosition(tmp).clone(), k = seg(t, 27, 30);
      camP = V(lw.x + .32 - .08 * k, lw.y + .08, lw.z + .6 - .15 * k); camL = lw; fov = 30; focus = camP.distanceTo(lw); aperture = 22;
      bLamp = .45 + .25 * Math.max(0, Math.sin(t * P(400)));
    } else if (t < 34) {                                                            // shot 6b: the den, the badger lifts the lantern to the cub
      scene = sD; place(sD, badger); badger.visible = true; fox.visible = false;
      badger.position.set(.6, 0, .5); badger.rotation.y = -2.25; const lift = seg(t, 31, 32.6);
      ub.arms.forEach((a) => a.rotation.x = -.3 - 1.0 * lift); lampB.position.set(0, .62 + .3 * lift, .36 + .15 * lift);
      ub.head.rotation.set(.15, 0, 0); bLamp = .45;
      const k = seg(t, 30, 34); camP = vl(V(2.9, 1.5, 3.1), V(2.5, 1.35, 2.6), k); camL = V(-.6, .5, -.6); fov = 48; focus = camP.distanceTo(V(-.4, .5, -.4)); aperture = 4;
    } else {                                                                        // shot 7: side by side, they fix it
      scene = sD; place(sD, badger); place(sD, fox); badger.visible = true;
      poseFox(V(-.45, .0, 1.1), .35, .25, .35, 0, t); badger.position.set(.75, 0, .85); badger.rotation.y = -.45;
      ub.arms.forEach((a, i) => a.rotation.set(-1.0 + .12 * Math.sin(t * P(90) + i), 0, 0)); ub.head.rotation.set(.35, 0, 0);
      lampB.position.set(-.08, .42, .48);
      const fixedK = seg(t, 37.2, 37.6); bLamp = t < 35.6 ? .45 : t < 37.2 ? .4 + .6 * Math.max(0, Math.sin(t * P(520))) : lerp(.9, 1.6, fixedK);
      const sh = .012; camP = V(.15 + Math.sin(t * P(97)) * sh, 1.15 + Math.sin(t * P(131)) * sh, 4.3 + Math.sin(t * P(71)) * sh);
      camL = V(.1, .6, .9); roll = Math.sin(t * P(53)) * .008; fov = 46; focus = camP.distanceTo(V(.1, .6, .9)); aperture = 7;
    }
    // characters' idle life
    if (fox.visible) { const lp = uf.lamp.userData; lp.light.intensity = .9 * flick(t, 0) * foxLampGain; lp.glass.emissiveIntensity = 2.2 * flick(t, 0); }
    { const lp = lampB.userData; lp.light.intensity = 1.8 * bLamp * flick(t, 1.7); lp.glass.emissiveIntensity = 3 * bLamp; lp.flame.scale.y = lp.flame.userData.sy * (.7 + .3 * bLamp); }
    if (t >= 9 && t < 15) owl.userData.jaw.rotation.x = t > 12.7 && t < 14.8 ? Math.max(0, Math.sin(t * P(250))) * .5 : 0; else owl.userData.jaw.rotation.x = 0;
    owl.userData.head.rotation.set(Math.sin(t * P(8)) * .05, Math.sin(t * P(6)) * .15, 0);
    owl.userData.light.intensity = 1.6 * flick(t, 3);
    // the cub coughs
    if (scene === sD) { const cough = [30.7, 32.1, 33.4, 35.2, 37.9, 39.2].reduce((m, c) => Math.max(m, t > c && t < c + .5 ? Math.sin((t - c) / .5 * Math.PI) : 0), 0);
      cub.userData.head.rotation.x = .3 - cough * .35; cub.userData.head.position.y = .95 + cough * .04;
      const hw = cub.userData.head.getWorldPosition(tmp2); breath.position.set(hw.x + .1, hw.y + .02, hw.z + .12); breath.material.opacity = cough * .35; breath.scale.setScalar(.12 + cough * .2);
      hearth.intensity = 7 * flick(t, 5);
      for (const p of sparks) { const age = t - p.t0, on = age > 0 && age < .6; p.s.visible = on;
        if (on) { const lw = lampB.getWorldPosition(tmp); p.s.position.set(lw.x + Math.cos(p.a) * p.v * age, lw.y + p.up * age - 2.5 * age * age, lw.z + Math.sin(p.a) * p.v * age); p.s.material.opacity = 1 - age / .6; } } }
    // lights out everywhere but the owl's window, gold sky in the payoff
    sky.material.uniforms.gold.value = gold;
    moon.material.color.set(gold > 0 ? C("#dfe9ff").lerp(C("#ffd27a"), gold) : C("#dfe9ff"));
    moonHalo.material.color.set(C("#7fa6d6").lerp(C("#ffbe5a"), gold)); moonHalo.material.opacity = .55 + .3 * gold;
    hemi.color.set(C("#5f84b0").lerp(C("#d9a060"), gold * .6)); sV.fog.color.set(C("#16263b").lerp(C("#6a5040"), gold * .7));
    for (const f of fogs) f.m.position.set(f.x + Math.sin(t * P(f.n) + f.ph) * 1.5, f.m.position.y, f.z + Math.cos(t * P(f.n) + f.ph) * 1);
    const gp = lampB.getWorldPosition(tmp2); iceGlow.position.set(gp.x, .03, gp.z); iceGlow.visible = badger.visible && scene === sV;
    iceGlow.material.opacity = .45 + .15 * Math.sin(t * P(13));
    // camera, rim light, snow
    cam.fov = fov; cam.updateProjectionMatrix(); cam.position.copy(camP);
    cam.up.set(0, 1, 0); if (Math.abs(camP.x - camL.x) < .01 && Math.abs(camP.z - camL.z) < .01) cam.up.set(0, 0, -1);
    cam.lookAt(camL); cam.rotateZ(roll);
    rim.position.copy(camL).add(camL.clone().sub(camP).normalize().multiplyScalar(10)).add(V(0, 6, 0)); rim.target.position.copy(camL);
    if (scene === sV) { if (snowPts.parent !== sV) sV.add(snowPts);
      for (let i = 0; i < SNOW; i++) { const f = flakes[i], y = f.y - f.k * BOX * t / TOTAL, x = f.x + f.dx * Math.sin(t * P(f.k) + i);
        snowPos[i * 3] = camP.x + wrap(x - camP.x); snowPos[i * 3 + 1] = camP.y + wrap(y - camP.y); snowPos[i * 3 + 2] = camP.z + wrap(f.z - camP.z); }
      snowGeo.attributes.position.needsUpdate = true; }
    post.uniforms.focus.value = focus; post.uniforms.aperture.value = aperture; post.uniforms.time.value = t;
    renderer.setRenderTarget(rt); renderer.render(scene, cam); renderer.setRenderTarget(null); renderer.render(postScene, postCam);
  }
  window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
  renderAt(0);
  const tl = gsap.timeline({ paused: true }); tl.set({}, {}, TOTAL); window.__timelines["world"] = tl;
})();

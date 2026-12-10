"""SVG character rig, copied from money-zero/build.py (Char, Scene, P/O tween helpers)."""
import math, os

W, H = 1080, 1920

INK = '#2a1d1a'
L1, L2 = 120, 118  # upper arm, forearm (shoulder->elbow, elbow->hand centre)

SPECS = {
    'maya': dict(skin='#8d5a3b', hair='puff', hairc='#2b1a12', top='#e8a93b', sleeve='#e8a93b', pants='#3d5a80', shoe='#f4f4f4',
                 outfit='hoodie', extra=''),
    'leo': dict(skin='#f1c7a3', hair='cap-front', hairc='#b5532a', cap='#2f8f6b', top='#f4f4f2', sleeve='#f4f4f2', pants='#3b3b40',
                shoe='#5a3a22', outfit='apron', apron='#2f8f6b', extra='beard'),
    'rosa': dict(skin='#c98e62', hair='bun-straw', hairc='#b9b4ad', top='#c0392b', sleeve='#c0392b', pants='#4a78a8', shoe='#6b4a2b',
                 outfit='overalls', extra=''),
    'sam': dict(skin='#6b4027', hair='cap-side', hairc='#1b1b1b', cap='#f07b2a', top='#26324a', sleeve='#26324a', pants='#2b2b2b',
                shoe='#111', outfit='jacket', extra=''),
    'bruno': dict(skin='#f0c09a', hair='chef', hairc='#5a3a22', top='#f7f5ef', sleeve='#f7f5ef', pants='#4a4a52', shoe='#222',
                  outfit='chef', extra='mustache'),
    'kim': dict(skin='#e7b48f', hair='bob', hairc='#e86a9a', top='#222226', sleeve='#222226', pants='#2f3b4c', shoe='#e86a9a',
                outfit='barber', apron='#8a8f99', extra=''),
}


def shade(hex_color, f):
    c = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(v * f))) for v in c)


def T(tx, ty, a=0, sx=1, sy=1):
    return f'translate({tx:.2f} {ty:.2f}) rotate({a:.2f}) scale({sx:.3f} {sy:.3f})'


def joint(id, tx, ty, a=0, sx=1, sy=1, body='', extra=''):
    return (f'<g id="{id}" data-tx="{tx}" data-ty="{ty}" data-a="{a}" data-sx="{sx}" data-sy="{sy}" '
            f'transform="{T(tx, ty, a, sx, sy)}"{extra}>{body}</g>')


PROPS = {
    'phone': '<rect x="-30" y="-58" width="60" height="104" rx="11" fill="#1f2128"/><rect x="-23" y="-49" width="46" height="82" rx="5" fill="#7fd6ff"/>',
    'card': '<rect x="-42" y="-30" width="84" height="54" rx="7" fill="#3a7bd5"/><rect x="-32" y="-18" width="17" height="13" rx="2" fill="#f2c94c"/><rect x="-42" y="6" width="84" height="7" fill="#24508f"/>',
    'eggs': '<ellipse cx="-30" cy="-18" rx="17" ry="21" fill="#fffaf0"/><ellipse cx="0" cy="-22" rx="17" ry="21" fill="#fff3dc"/><ellipse cx="30" cy="-18" rx="17" ry="21" fill="#fffaf0"/><rect x="-58" y="-8" width="116" height="44" rx="6" fill="#cdb78a"/><path d="M-58 4 H58" stroke="#a8925f" stroke-width="5"/>',
    'fuel': '<rect x="-40" y="-20" width="80" height="96" rx="9" fill="#d63031"/><rect x="-24" y="-38" width="40" height="22" rx="6" fill="none" stroke="#a82020" stroke-width="9"/><path d="M28 -18 L48 -46" stroke="#333" stroke-width="10" stroke-linecap="round"/><path d="M-26 12 L26 56 M26 12 L-26 56" stroke="#a82020" stroke-width="7"/>',
    'bread': '<g transform="rotate(-25)"><ellipse cx="0" cy="0" rx="100" ry="21" fill="#d99a4e"/><path d="M-60 -6 l18 12 M-20 -8 l18 12 M20 -8 l18 12 M60 -6 l14 10" stroke="#b5732f" stroke-width="5" stroke-linecap="round"/></g>',
    'scissors': '<g transform="rotate(-40)"><circle cx="-10" cy="22" r="11" fill="none" stroke="#e86a9a" stroke-width="7"/><circle cx="12" cy="22" r="11" fill="none" stroke="#e86a9a" stroke-width="7"/><path d="M-4 12 L10 -48 M6 12 L-8 -48" stroke="#c9ced6" stroke-width="7" stroke-linecap="round"/></g>',
    'pencil': '<g transform="rotate(35)"><rect x="-8" y="-70" width="16" height="80" fill="#f2c94c"/><path d="M-8 10 L0 30 L8 10 Z" fill="#f0d9b5"/><path d="M-3 22 L0 30 L3 22 Z" fill="#333"/><rect x="-8" y="-80" width="16" height="12" fill="#e86a9a"/></g>',
    'note': '<rect x="-70" y="-46" width="140" height="80" rx="6" fill="#bfe3b4" stroke="#4f8a4a" stroke-width="5"/><text x="0" y="12" text-anchor="middle" font-family="Archivo Black" font-size="40" fill="#2f6a2b">$</text>',
}


def hair_back(s):
    h, c = s['hair'], s['hairc']
    if h == 'puff':
        return (f'<circle cx="0" cy="-205" r="72" fill="{c}"/><circle cx="-62" cy="-175" r="50" fill="{c}"/>'
                f'<circle cx="62" cy="-175" r="50" fill="{c}"/><rect x="-40" y="-160" width="80" height="16" rx="8" fill="#e05a4f"/>')
    if h == 'bob':
        return f'<path d="M-100 -30 Q-114 -205 0 -208 Q114 -205 100 -30 Z" fill="{c}"/>'
    if h == 'bun-straw':
        return f'<circle cx="0" cy="-190" r="34" fill="{c}"/>'
    return ''


def hair_front(s):
    h, c = s['hair'], s['hairc']
    if h == 'puff':
        return f'<path d="M-85 -98 Q-88 -192 0 -194 Q88 -192 85 -98 Q62 -152 0 -150 Q-58 -152 -85 -98 Z" fill="{c}"/>'
    if h == 'bob':
        return f'<path d="M-88 -92 Q-92 -197 0 -198 Q92 -197 88 -92 L74 -128 Q0 -116 -74 -128 Z" fill="{c}"/>'
    if h == 'bun-straw':
        return (f'<path d="M-85 -95 Q-82 -186 0 -188 Q82 -186 85 -95 Q42 -142 0 -142 Q-42 -142 -85 -95 Z" fill="{c}"/>'
                '<path d="M-72 -168 Q-66 -246 0 -248 Q66 -246 72 -168 Z" fill="#e8c06a" stroke="#b88a35" stroke-width="4"/>'
                '<rect x="-72" y="-192" width="144" height="17" fill="#c0392b"/>'
                '<ellipse cx="0" cy="-166" rx="138" ry="24" fill="#e2b65b" stroke="#b88a35" stroke-width="4"/>')
    if h in ('cap-front', 'cap-side'):
        cap = s['cap']
        out = f'<path d="M-86 -100 Q-90 -150 -70 -165 L70 -165 Q90 -150 86 -100 Q60 -128 0 -130 Q-60 -128 -86 -100 Z" fill="{c}"/>'
        out += f'<path d="M-88 -128 Q-84 -222 0 -222 Q84 -222 88 -128 Z" fill="{cap}"/><circle cx="0" cy="-222" r="8" fill="{shade(cap, .75)}"/>'
        if h == 'cap-front':
            out += f'<path d="M-96 -130 Q0 -150 96 -130 Q90 -108 0 -116 Q-90 -108 -96 -130 Z" fill="{shade(cap, .75)}"/>'
        else:
            out += f'<path d="M-20 -132 Q70 -150 135 -124 Q80 -108 -20 -116 Z" fill="{shade(cap, .75)}"/>'
        return out
    if h == 'chef':
        return (f'<path d="M-86 -100 Q-88 -150 -70 -160 L70 -160 Q88 -150 86 -100 Q60 -124 0 -126 Q-60 -124 -86 -100 Z" fill="{c}"/>'
                '<circle cx="-48" cy="-238" r="46" fill="#fff" stroke="#d9d6cf" stroke-width="4"/><circle cx="48" cy="-238" r="46" fill="#fff" stroke="#d9d6cf" stroke-width="4"/>'
                '<circle cx="0" cy="-262" r="56" fill="#fff" stroke="#d9d6cf" stroke-width="4"/>'
                '<rect x="-74" y="-206" width="148" height="48" rx="8" fill="#fff" stroke="#d9d6cf" stroke-width="4"/>')
    return ''


def mouths(c):
    m = '#5b1f24'
    shapes = {
        'smile': f'<path d="M-22 -52 Q0 -32 22 -52" fill="none" stroke="{m}" stroke-width="7" stroke-linecap="round"/>',
        'grin': f'<path d="M-32 -56 Q0 -4 32 -56 Z" fill="{m}"/><path d="M-27 -54 Q0 -46 27 -54 L25 -49 Q0 -41 -25 -49 Z" fill="#fff"/>',
        'o': f'<ellipse cx="0" cy="-42" rx="14" ry="19" fill="{m}"/>',
        'frown': f'<path d="M-20 -36 Q0 -54 20 -36" fill="none" stroke="{m}" stroke-width="7" stroke-linecap="round"/>',
        'flat': f'<path d="M-17 -44 L17 -44" stroke="{m}" stroke-width="7" stroke-linecap="round"/>',
    }
    return ''.join(f'<g id="{c}-m-{k}" opacity="{1 if k == "smile" else 0}">{v}</g>' for k, v in shapes.items())


def head(c, s):
    sk, dk = s['skin'], shade(s['skin'], .8)
    face = (f'<circle cx="-80" cy="-92" r="17" fill="{sk}"/><circle cx="80" cy="-92" r="17" fill="{sk}"/>'
            f'<ellipse cx="0" cy="-95" rx="82" ry="92" fill="{sk}"/>')
    beard = ''
    if s['extra'] == 'beard':
        beard = f'<path d="M-80 -95 Q-82 0 0 6 Q82 0 80 -95 Q70 -40 40 -30 Q0 -18 -40 -30 Q-70 -40 -80 -95 Z" fill="{s["hairc"]}"/>'
    eyes = joint(f'{c}-eyes', 0, -100, body=(
        '<ellipse cx="-30" cy="0" rx="10" ry="14" fill="#1d1d1f"/><ellipse cx="30" cy="0" rx="10" ry="14" fill="#1d1d1f"/>'
        '<circle cx="-27" cy="-5" r="3.5" fill="#fff"/><circle cx="33" cy="-5" r="3.5" fill="#fff"/>'))
    brow = f'<path d="M-15 2 Q0 -6 15 2" fill="none" stroke="{shade(s["hairc"], .7) if s["hair"] != "chef" else "#5a3a22"}" stroke-width="7" stroke-linecap="round"/>'
    brows = joint(f'{c}-bl', -30, -130, body=brow) + joint(f'{c}-br', 30, -130, body=brow)
    nose = f'<path d="M-3 -78 Q7 -68 -2 -62" fill="none" stroke="{dk}" stroke-width="5" stroke-linecap="round"/>'
    cheeks = '<ellipse cx="-52" cy="-60" rx="15" ry="9" fill="#ff7f8a" opacity=".35"/><ellipse cx="52" cy="-60" rx="15" ry="9" fill="#ff7f8a" opacity=".35"/>'
    mus = ''
    if s['extra'] == 'mustache':
        mus = '<path d="M-44 -58 Q-22 -78 0 -63 Q22 -78 44 -58 Q22 -50 0 -57 Q-22 -50 -44 -58 Z" fill="#5a3a22"/>'
    body = hair_back(s) + face + beard + cheeks + eyes + brows + nose + mouths(c) + mus + hair_front(s)
    body += f'<path id="{c}-sweat" opacity="0" d="M92 -150 Q104 -128 92 -120 Q80 -128 92 -150 Z" fill="#7fd6ff"/>'
    return joint(f'{c}-head', 0, -535, body=body)


def torso(s):
    t, p, o = s['top'], s['pants'], s['outfit']
    out = (f'<rect x="-66" y="-300" width="48" height="285" rx="22" fill="{p}"/><rect x="18" y="-300" width="48" height="285" rx="22" fill="{p}"/>'
           f'<ellipse cx="-50" cy="-16" rx="46" ry="21" fill="{s["shoe"]}"/><ellipse cx="50" cy="-16" rx="46" ry="21" fill="{s["shoe"]}"/>'
           f'<rect x="-86" y="-320" width="172" height="62" rx="20" fill="{p}"/>'
           f'<rect x="-22" y="-565" width="44" height="50" fill="{shade(s["skin"], .88)}"/>'
           f'<rect x="-96" y="-527" width="192" height="240" rx="62" fill="{t}"/>')
    if o == 'hoodie':
        out += ('<path d="M-56 -526 Q0 -470 56 -526" fill="none" stroke="#c98b22" stroke-width="15" stroke-linecap="round"/>'
                '<path d="M-18 -505 L-22 -445 M18 -505 L22 -445" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
                '<rect x="-62" y="-370" width="124" height="56" rx="18" fill="#d6982f"/>')
    elif o == 'apron':
        a = s['apron']
        out += (f'<rect x="-74" y="-470" width="148" height="300" rx="20" fill="{a}"/><path d="M-60 -470 L-40 -530 M60 -470 L40 -530" stroke="{a}" stroke-width="10"/>'
                f'<rect x="-40" y="-360" width="80" height="44" rx="8" fill="{shade(a, .8)}"/>')
    elif o == 'overalls':
        out += ('<path d="M-96 -470 H96 M-96 -420 H96 M-40 -527 V-290 M40 -527 V-290" stroke="#9b2c20" stroke-width="5" opacity=".6"/>'
                '<rect x="-62" y="-455" width="124" height="175" rx="16" fill="#4a78a8"/><path d="M-50 -455 L-66 -525 M50 -455 L66 -525" stroke="#4a78a8" stroke-width="16"/>'
                '<circle cx="-44" cy="-440" r="8" fill="#f2c94c"/><circle cx="44" cy="-440" r="8" fill="#f2c94c"/>')
    elif o == 'jacket':
        out += ('<path d="M0 -527 V-290" stroke="#151b29" stroke-width="5"/><rect x="-96" y="-400" width="192" height="20" fill="#d9e14a"/>'
                '<path d="M-40 -527 L0 -490 L40 -527" fill="none" stroke="#151b29" stroke-width="7"/>')
    elif o == 'chef':
        out += ('<rect x="-96" y="-527" width="192" height="240" rx="62" fill="none" stroke="#d9d6cf" stroke-width="5"/>'
                '<path d="M-34 -530 L0 -490 L34 -530 Z" fill="#c0392b"/>'
                + ''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="#c9c4b8"/>' for x in (-28, 28) for y in (-460, -410, -360)))
    elif o == 'barber':
        a = s['apron']
        out += (f'<rect x="-76" y="-480" width="152" height="300" rx="20" fill="{a}"/><path d="M-30 -360 L-10 -410 M-10 -360 L-30 -410" stroke="#dfe3e8" stroke-width="5"/>'
                '<circle cx="-30" cy="-352" r="6" fill="none" stroke="#e86a9a" stroke-width="4"/><circle cx="-10" cy="-352" r="6" fill="none" stroke="#e86a9a" stroke-width="4"/>')
    return out


def arm(c, s, side, a, b, prop=None, props_hidden=()):
    sl, sk = s['sleeve'], s['skin']
    pid = f'{c}-hold{side}'
    held = ''
    for name in ([prop] if prop else []) + list(props_hidden):
        held += f'<g id="{c}-{name}" opacity="{1 if name == prop else 0}">{PROPS[name]}</g>'
    hold = joint(pid, 0, L2, a=-(a + b), body=held)
    fore = joint(f'{c}-fore{side}', 0, L1, a=b, body=(f'<rect x="-20" y="-6" width="40" height="{L2 - 4}" rx="20" fill="{sl}"/>'
                                                     f'<circle cx="0" cy="{L2}" r="25" fill="{sk}"/>' + hold))
    up = f'<rect x="-23" y="-14" width="46" height="{L1 + 20}" rx="23" fill="{sl}"/>'
    return joint(f'{c}-arm{side}', -92 if side == 'L' else 92, -505, a=a, body=up + fore)


class Char:
    def __init__(self, scene, name, x, y, sc=1.0, armL=(10, -6), armR=(-10, 6), propL=None, propR=None, hiddenL=(), hiddenR=()):
        self.id, self.s, self.x, self.y, self.sc = f'{scene.id}-{name}', SPECS[name], x, y, sc
        self.angles = {'L': armL, 'R': armR}
        self.props = {'L': (propL, hiddenL), 'R': (propR, hiddenR)}
        self.scene = scene
        self.mood = 'smile'
        self.eye = dict(tx=0, sx=1, sy=1)
        self.brow = (0, 0, 0)

    def svg(self):
        c, s = self.id, self.s
        body = (torso(s) + head(c, s) + arm(c, s, 'L', *self.angles['L'], self.props['L'][0], self.props['L'][1])
                + arm(c, s, 'R', *self.angles['R'], self.props['R'][0], self.props['R'][1]))
        return joint(c, self.x, self.y, sx=self.sc, sy=self.sc, body=body)

    # world point -> character local
    def local(self, wx, wy):
        return (wx - self.x) / self.sc, (wy - self.y) / self.sc

    def ik(self, side, wx, wy, elbow):
        sx, sy = (-92 if side == 'L' else 92), -505
        tx, ty = self.local(wx, wy)
        dx, dy = tx - sx, ty - sy
        d = min(math.hypot(dx, dy), L1 + L2 - 2)
        beta = math.atan2(dy, dx)
        alpha = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
        p1 = beta + elbow * alpha
        ex, ey = sx + L1 * math.cos(p1), sy + L1 * math.sin(p1)
        p2 = math.atan2(ty - ey, tx - ex)
        a = math.degrees(p1) - 90
        b = math.degrees(p2 - p1)
        b = (b + 180) % 360 - 180
        return a, b

    def reach(self, side, at, dur, wx, wy, elbow=1, ease='power2.inOut'):
        a, b = self.ik(side, wx, wy, elbow)
        self.pose(side, at, dur, a, b, ease)

    def rl(self, side, at, dur, lx, ly, elbow=1, ease='power2.inOut'):
        self.reach(side, at, dur, self.x + lx * self.sc, self.y + ly * self.sc, elbow, ease)

    def pose(self, side, at, dur, a, b, ease='power2.inOut'):
        c = self.id
        self.scene.P(f'{c}-arm{side}', at, dur, dict(a=round(a, 2)), ease)
        self.scene.P(f'{c}-fore{side}', at, dur, dict(a=round(b, 2)), ease)
        self.scene.P(f'{c}-hold{side}', at, dur, dict(a=round(-(a + b), 2)), ease)
        self.angles[side] = (a, b)

    def face(self, at, mood, brows=None, eyes=None):
        c, sc = self.id, self.scene
        presets = {'smile': (0, 0, 0, 1), 'grin': (0, 0, -8, 1.0), 'o': (0, 0, -16, 1.22), 'frown': (-14, 14, -4, 1), 'flat': (6, -6, 0, 1)}
        bl, br, by, es = presets[mood]
        if brows: bl, br, by = brows
        if mood != self.mood:
            sc.O(f'#{c}-m-{self.mood}', at, .08, 1, 0)
            sc.O(f'#{c}-m-{mood}', at, .08, 0, 1)
            # a take: tiny squash on the head as the face changes
            sc.P(f'{c}-head', at - .06, .07, dict(sy=.95, sx=1.03), 'power2.in')
            sc.P(f'{c}-head', at + .01, .16, dict(sy=1, sx=1), 'back.out(3)')
            self.mood = mood
        if (bl, br, by) != self.brow:
            sc.P(f'{c}-bl', at, .12, dict(a=bl, ty=-130 + by))
            sc.P(f'{c}-br', at, .12, dict(a=br, ty=-130 + by))
            self.brow = (bl, br, by)
        if eyes is None: eyes = es
        if eyes != self.eye['sx']:
            sc.P(f'{c}-eyes', at, .1, dict(sx=eyes, sy=eyes), 'back.out(2)')
            self.eye.update(sx=eyes, sy=eyes)

    def look(self, at, dx, dur=.15):
        self.scene.P(f'{self.id}-eyes', at, dur, dict(tx=dx))
        self.eye['tx'] = dx

    def blink(self, at):
        sy = self.eye['sy']
        self.scene.P(f'{self.id}-eyes', at, .05, dict(sy=.1), 'power1.in')
        self.scene.P(f'{self.id}-eyes', at + .06, .07, dict(sy=sy), 'power1.out')

    def tilt(self, at, dur, a, ease='power2.inOut'):
        self.scene.P(f'{self.id}-head', at, dur, dict(a=a), ease)

    def swap(self, at, side, old, new):
        self.scene.O(f'#{self.id}-{old}', at, .06, 1, 0)
        self.scene.O(f'#{self.id}-{new}', at, .06, 0, 1)


class Scene:
    def __init__(self, id, start, end):
        self.id, self.start, self.end = id, start, end
        self.dur = round(end - start, 3)
        self.calls = []  # (t, seq, js)
        self.back, self.front, self.html, self.css = '', '', '', ''
        self.chars = []
        self.js_extra = []

    def t(self, absolute):  # absolute film time -> scene time
        return round(absolute - self.start, 3)

    def add(self, at, js):
        self.calls.append((at, len(self.calls), js))

    def P(self, id, at, dur, props, ease='power2.inOut'):
        p = ','.join(f'{k}:{v}' for k, v in props.items())
        self.add(at, f'P("{id}",{at:.3f},{dur:.3f},{{{p}}},"{ease}");')

    def O(self, sel, at, dur, a, b):
        self.add(at, f'O("{sel}",{at:.3f},{dur:.3f},{a},{b});')

    def raw(self, at, js):
        self.add(at, js)

    def char(self, *a, **k):
        ch = Char(self, *a, **k)
        self.chars.append(ch)
        return ch

    def render(self):
        calls = sorted(self.calls, key=lambda c: (c[0], c[1]))
        js = '\n'.join(c[2] for c in calls)
        chars = ''.join(ch.svg() for ch in self.chars)
        return f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; font-family: "Archivo Black"; }}
    #root svg {{ position: absolute; inset: 0; }}
{self.css}
  </style>
  <div id="root" data-composition-id="{self.id}" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
    <svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">
{self.back}
{chars}
{self.front}
    </svg>
{self.html}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const S = {{}};
      const st = (id) => {{
        if (!S[id]) {{ const el = document.getElementById(id), d = el.dataset;
          S[id] = {{ el, tx: +d.tx, ty: +d.ty, a: +d.a, sx: +d.sx, sy: +d.sy }}; }}
        return S[id];
      }};
      const tf = (s) => `translate(${{s.tx}} ${{s.ty}}) rotate(${{s.a}}) scale(${{s.sx}} ${{s.sy}})`;
      // rig joint: tween the SVG transform attribute from its last state
      function P(id, at, dur, props, ease) {{
        const s = st(id), from = tf(s); Object.assign(s, props);
        tl.fromTo(s.el, {{ attr: {{ transform: from }} }}, {{ attr: {{ transform: tf(s) }}, duration: dur, ease, immediateRender: false }}, at);
      }}
      function O(sel, at, dur, a, b) {{
        tl.fromTo(sel, {{ opacity: a }}, {{ opacity: b, duration: dur, ease: "none", immediateRender: false }}, at);
      }}
{chr(10).join(self.js_extra)}
{js}
      tl.set({{}}, {{}}, {self.dur});
      window.__timelines["{self.id}"] = tl;
    }})();
  </script>
</template>
'''


def idle_blinks(ch, times):
    for t in times:
        ch.blink(t)



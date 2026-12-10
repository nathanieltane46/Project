"""Generates index.html and compositions/*.html for 'What if every bank account hit zero?'.
Characters are SVG rigs (head, eyes, brows, mouths, two-bone arms with hand-held props).
Edit here and re-run: python3 build.py"""
import math, os

W, H = 1080, 1920
VO = [0.2, 3.75, 6.1, 11.0, 16.0, 21.1]          # narration line starts (s)
VO_LEN = [3.23, 1.56, 4.50, 4.45, 4.49, 3.15]
SCENES = [("s1", 0, 3.7), ("s2", 3.7, 5.95), ("s3", 5.95, 10.85), ("s4", 10.85, 14.15),
          ("s5", 14.15, 15.9), ("s6", 15.9, 21.0), ("s7", 21.0, 24.5), ("s8", 24.5, 28.8)]
TOTAL = 28.8
CAPS = [(0.25, .85, "AT MIDNIGHT,"), (1.12, 1.81, "EVERY BANK"), (1.81, 2.73, "ACCOUNT ON EARTH"), (2.73, 3.5, "HITS <b>ZERO.</b>"),
        (3.75, 4.5, "YOUR CARD?"), (4.64, 5.6, "<b>DECLINED.</b>"),
        (6.1, 6.85, "MOST MONEY"), (6.85, 7.7, "ONLY EXISTS"), (7.8, 8.31, "AS NUMBERS"), (8.31, 9.3, "IN A COMPUTER."), (9.53, 10.8, "SO IT'S JUST <b>GONE.</b>"),
        (11.0, 11.65, "BY MORNING,"), (11.65, 12.3, "PEOPLE START"), (12.3, 12.85, "TRADING."), (13.04, 14.1, "<b>EGGS</b> FOR <b>FUEL.</b>"),
        (14.28, 15.7, "A <b>HAIRCUT</b> FOR <b>BREAD.</b>"),
        (16.0, 16.75, "THEN SOMEONE"), (16.75, 17.36, "WRITES DOWN"), (17.36, 18.4, "WHO OWES WHAT,"), (18.54, 19.71, "AND EVERYONE AGREES"),
        (19.71, 20.8, "TO <b>TRUST</b> THE LIST."), (21.1, 22.45, "CONGRATULATIONS."), (22.65, 23.1, "YOU JUST"), (23.1, 24.4, "REINVENTED <b>MONEY.</b>")]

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


# ---------------------------------------------------------------- scenes
scenes = {}


def bedroom(sc, clock=True):
    sc.back = ('<defs><linearGradient id="%s-wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d2547"/><stop offset="1" stop-color="#34407a"/></linearGradient></defs>'
               '<rect width="1080" height="1920" fill="url(#%s-wall)"/>' % (sc.id, sc.id) +
               '<rect x="0" y="1150" width="1080" height="770" fill="#5b4a7a"/><rect x="0" y="1150" width="1080" height="14" fill="#7a679c"/>'
               '<ellipse cx="540" cy="1215" rx="420" ry="42" fill="#6d5a90"/>'
               # window with moon
               '<rect x="760" y="700" width="230" height="300" rx="10" fill="#101633" stroke="#c9b37a" stroke-width="12"/>'
               '<circle cx="900" cy="780" r="36" fill="#f6e7b0"/><circle cx="886" cy="772" r="32" fill="#101633"/>'
               '<path d="M875 700 V1000 M760 850 H990" stroke="#c9b37a" stroke-width="8"/>'
               '<circle cx="800" cy="930" r="3" fill="#fff"/><circle cx="950" cy="960" r="2.5" fill="#fff"/>'
               # lamp + nightstand left
               '<rect x="90" y="980" width="170" height="175" rx="10" fill="#8a5a3c"/><rect x="104" y="1030" width="142" height="10" fill="#6d4630"/>'
               '<rect x="165" y="880" width="18" height="100" fill="#3b2a20"/><path d="M120 880 L228 880 L205 810 L143 810 Z" fill="#f2c94c"/>'
               '<ellipse cx="174" cy="900" rx="150" ry="70" fill="#f2c94c" opacity=".08"/>')
    if not clock:
        return
    hand = 'M0 0 V-62'
    sc.back += ('<g transform="translate(175 470)"><circle r="92" fill="#f4efe1" stroke="#c9b37a" stroke-width="10"/>'
                + ''.join(f'<rect x="-3" y="-82" width="6" height="14" fill="#6b5a4a" transform="rotate({k * 30})"/>' for k in range(12)) +
                '<path d="M0 0 V-44" stroke="#2a1d1a" stroke-width="10" stroke-linecap="round" transform="rotate(-2)"/>'
                + joint(f'{sc.id}-minute', 0, 0, a=-6, body=f'<path d="{hand}" stroke="#2a1d1a" stroke-width="7" stroke-linecap="round"/>') +
                '<circle r="8" fill="#c0392b"/></g>')


# S1 hook: balance drains to zero at midnight
s1 = Scene('s1', 0, 3.7)
bedroom(s1)
maya1 = s1.char('maya', 560, 1440, .9, propR='phone')
s1.css = '''
    #s1-card { position: absolute; left: 330px; top: 300px; width: 560px; height: 330px; border-radius: 34px; background: #fffaf0;
      box-shadow: 0 24px 0 #c9b37a; padding: 34px 40px; color: #2a1d1a; }
    #s1-card .lbl { font-family: "Nunito"; font-weight: 800; font-size: 34px; letter-spacing: .08em; color: #8a7a6a; }
    #s1-amt { font-size: 92px; line-height: 1.25; margin-top: 18px; white-space: nowrap; }
    #s1-time { font-family: "Nunito"; font-weight: 800; font-size: 36px; color: #8a7a6a; margin-top: 8px; }'''
s1.html = '''    <div id="s1-card"><div class="lbl">MY ACCOUNT · BALANCE</div><div id="s1-amt">$4,182.50</div><div id="s1-time"><span id="s1-t1">11:59 PM</span><span id="s1-t2" style="position:absolute;left:40px;opacity:0">12:00 AM</span></div></div>'''
s1.js_extra = ['''      const amt = document.getElementById("s1-amt"), bal = { v: 4182.5 };
      const fmt = (v) => "$" + v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      tl.fromTo(bal, { v: 4182.5 }, { v: 0, duration: .75, ease: "power2.in", immediateRender: false,
        onUpdate: () => { amt.textContent = fmt(bal.v); } }, 2.3);
      tl.fromTo("#s1-t1", { opacity: 1 }, { opacity: 0, duration: .05, immediateRender: false }, .6);
      tl.fromTo("#s1-t2", { opacity: 0 }, { opacity: 1, duration: .05, immediateRender: false }, .6);
      tl.fromTo("#s1-amt", { color: "#2a1d1a" }, { color: "#d63031", duration: .1, immediateRender: false }, 3.0);
      tl.fromTo("#s1-card", { x: 0 }, { x: 14, duration: .05, yoyo: true, repeat: 5, ease: "none", immediateRender: false }, 3.05);''']
# phone held at chest, she looks down at it
maya1.rl('R', 0, .01, 100, -320, elbow=1)
maya1.rl('L', 0, .01, -90, -230, elbow=-1)
maya1.tilt(0, .01, 4)
maya1.look(0, 8)
s1.P('s1-minute', .45, .2, dict(a=0), 'back.out(3)')
maya1.blink(.9)
maya1.tilt(1.1, .5, -3)
maya1.look(1.2, 0)
maya1.face(2.35, 'frown')
maya1.rl('R', 2.4, .5, 90, -360, elbow=1)
maya1.face(3.02, 'o')
s1.P('s1-maya', 2.96, .08, dict(sy=.97), 'power2.in')
s1.P('s1-maya', 3.04, .25, dict(sy=1), 'back.out(3)')
maya1.rl('L', 3.02, .2, -150, -470, elbow=-1, ease='back.out(2)')
scenes['s1'] = s1

# S2: card declined at the shop counter
s2 = Scene('s2', 3.7, 5.95)
s2.back = ('<rect width="1080" height="1920" fill="#f3e3c3"/>'
           + ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{c}"/>' for x, y, w, h, c in [
               (70, 360, 940, 18, '#b0855a'), (70, 560, 940, 18, '#b0855a'),
               (100, 268, 70, 92, '#e05a4f'), (180, 288, 60, 72, '#f2c94c'), (800, 290, 90, 70, '#e8a93b'), (900, 262, 60, 98, '#e86a9a'), (110, 470, 90, 90, '#2f8f6b'), (215, 490, 60, 70, '#e05a4f'),
               (760, 480, 80, 80, '#4a78a8'), (850, 460, 110, 100, '#f2c94c')]) +
           '<text x="540" y="340" text-anchor="middle" font-family="Archivo Black" font-size="56" fill="#b0855a">CORNER SHOP</text>')
leo2 = s2.char('leo', 300, 1180, 1.0)
s2.front = ('<rect x="40" y="900" width="1000" height="40" rx="12" fill="#a8714d"/><rect x="70" y="935" width="940" height="1000" fill="#8b5a3c"/>'
            '<g id="s2-reader" data-tx="482" data-ty="740" data-a="0" data-sx="1" data-sy="1" transform="translate(482 740) rotate(0) scale(1 1)"><rect width="120" height="170" rx="18" fill="#2b2f3a"/>'
            '<rect id="s2-scr" x="14" y="16" width="92" height="74" rx="8" fill="#71c4c0"/>'
            '<text id="s2-tap" x="60" y="64" text-anchor="middle" font-family="Archivo Black" font-size="30" fill="#123">TAP</text>'
            '<g id="s2-x" opacity="0"><rect x="14" y="16" width="92" height="74" rx="8" fill="#d63031"/><path d="M42 36 L78 72 M78 36 L42 72" stroke="#fff" stroke-width="10" stroke-linecap="round"/></g>'
            '<rect x="20" y="104" width="80" height="12" rx="6" fill="#444"/><rect x="20" y="126" width="80" height="12" rx="6" fill="#444"/></g>')
maya2 = s2.char('maya', 800, 1320, 1.05, propL='card')
s2.chars.remove(maya2)  # draw Maya in front of the counter
s2.front += maya2.svg()
maya2.reach('L', 0, .01, 700, 1040, elbow=1)
maya2.look(0, -10)
leo2.look(0, 10)
leo2.reach('R', 0, .01, 420, 930, elbow=-1)
leo2.reach('L', 0, .01, 230, 930, elbow=1)
maya2.reach('L', s2.t(3.8), .45, 545, 790, elbow=1, ease='power3.out')
leo2.look(s2.t(4.2), 14)
s2.O('#s2-x', s2.t(4.64), .05, 0, 1)
s2.P('s2-reader', s2.t(4.64), .05, dict(tx=488), 'none')
s2.P('s2-reader', s2.t(4.69), .05, dict(tx=476), 'none')
s2.P('s2-reader', s2.t(4.74), .08, dict(tx=482), 'power1.out')
maya2.face(s2.t(4.72), 'frown', eyes=1.1)
leo2.face(s2.t(4.78), 'flat', brows=(10, -10, -6))
leo2.tilt(s2.t(4.8), .3, 8)
s2.O('#s2-maya-sweat', s2.t(4.95), .1, 0, 1)
maya2.reach('L', s2.t(5.15), .45, 690, 1010, elbow=1)
maya2.tilt(s2.t(5.2), .35, -6)
leo2.blink(s2.t(5.5))
scenes['s2'] = s2

# S3: the numbers in the computer vanish
s3 = Scene('s3', 5.95, 10.85)
s3.back = ('<defs><linearGradient id="s3-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f1a2e"/><stop offset="1" stop-color="#1f3354"/></linearGradient></defs>'
           '<rect width="1080" height="1920" fill="url(#s3-bg)"/><rect x="0" y="1150" width="1080" height="770" fill="#16233a"/>'
           '<rect x="140" y="290" width="800" height="560" rx="30" fill="#2b2f3a"/><rect x="170" y="320" width="740" height="500" rx="14" fill="#0b1626"/>'
           '<rect x="500" y="850" width="80" height="90" fill="#2b2f3a"/><rect x="380" y="930" width="320" height="26" rx="12" fill="#2b2f3a"/>'
           '<g fill="#22324d">' + ''.join(f'<rect x="{x}" y="{y}" width="60" height="16" rx="4"/>' for x in (60, 980) for y in range(400, 1100, 60)) + '</g>')
s3.css = '''
    .s3-row { position: absolute; left: 210px; width: 660px; font-family: "Space Mono"; font-weight: 700; font-size: 46px; color: #63e6a1; white-space: nowrap; }
    .s3-row span { display: inline-block; }
    #s3-head { position: absolute; left: 210px; top: 345px; font-family: "Space Mono"; font-size: 32px; color: #8fb3d9; letter-spacing: .1em; }'''
rows = [('MAYA', '$4,182.50'), ('LEO', '$930.10'), ('ROSA', '$12,410.00'), ('SAM', '$2,077.35'), ('BRUNO', '$8,560.00'), ('KIM', '$3,305.90')]
html = '    <div id="s3-head">WORLD BANK DATABASE</div>\n'
for i, (n, v) in enumerate(rows):
    digits = ''.join(f'<span class="s3-d">{ch}</span>' for ch in v)
    html += f'    <div class="s3-row" id="s3-r{i}" style="top:{410 + i * 64}px"><span style="width:250px">{n}</span>{digits}<span class="s3-zero" style="position:absolute;left:250px;opacity:0;color:#ff6b6b">$0.00</span></div>\n'
s3.html = html
maya3 = s3.char('maya', 870, 1440, .85)
s3.js_extra = ['''      // deterministic scatter of every digit when the money is "gone"
      const rnd = (i) => { const x = Math.sin(i * 12.9898) * 43758.5453; return x - Math.floor(x); };
      document.querySelectorAll("#root .s3-d").forEach((el, i) => {
        tl.fromTo(el, { x: 0, y: 0, opacity: 1, rotation: 0 }, { x: (rnd(i) - .5) * 260, y: 220 + rnd(i + 7) * 380, rotation: (rnd(i + 3) - .5) * 300,
          opacity: 0, duration: .7, ease: "power2.in", immediateRender: false }, 3.6 + rnd(i + 11) * .35);
      });
      tl.fromTo(".s3-row", { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: .25, stagger: .12, immediateRender: false }, .1);
      tl.fromTo(".s3-row .s3-d", { color: "#63e6a1" }, { color: "#d9fff0", duration: .2, yoyo: true, repeat: 1, stagger: .01, immediateRender: false }, 1.9);
      tl.fromTo(".s3-zero", { opacity: 0 }, { opacity: 1, duration: .2, stagger: .08, immediateRender: false }, 4.35);''']
maya3.look(0, -10)
maya3.tilt(0, .01, -6)
maya3.rl('L', 1.0, .5, -160, -430, elbow=1)   # points up at the screen
maya3.look(1.0, -14)
maya3.blink(2.6)
maya3.rl('L', 3.0, .3, -90, -330, elbow=1)
maya3.face(3.62, 'o')
maya3.look(3.62, 0)
# the shrug
maya3.face(4.05, 'flat', brows=(-10, 10, -10), eyes=1)
maya3.rl('L', 4.0, .3, -170, -510, elbow=-1, ease='back.out(2)')
maya3.rl('R', 4.0, .3, 170, -510, elbow=1, ease='back.out(2)')
maya3.tilt(4.25, .3, 10)
scenes['s3'] = s3

# S4: eggs for fuel at the morning market
s4 = Scene('s4', 10.85, 14.15)
s4.back = ('<defs><linearGradient id="s4-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd6a5"/><stop offset="1" stop-color="#a8dadc"/></linearGradient></defs>'
           '<rect width="1080" height="1920" fill="url(#s4-sky)"/>'
           + joint('s4-sun', 820, 700, body='<circle r="80" fill="#ffb347"/><circle r="110" fill="#ffb347" opacity=".25"/>') +
           '<rect x="0" y="560" width="1080" height="600" fill="#e9d8b4"/>'
           + ''.join(f'<rect x="{x}" y="560" width="60" height="110" fill="{c}"/>' for x, c in zip(range(0, 1080, 60), ['#e05a4f', '#fff'] * 9)) +
           '<path d="M0 670 ' + ''.join(f'Q{x + 30} 700 {x + 60} 670 ' for x in range(0, 1080, 60)) + 'V560 H0 Z" fill="none"/>'
           '<rect x="60" y="760" width="300" height="160" rx="10" fill="#b0855a"/><rect x="720" y="760" width="300" height="160" rx="10" fill="#b0855a"/>'
           + ''.join(f'<circle cx="{x}" cy="745" r="22" fill="{c}"/>' for x, c in [(110, '#e05a4f'), (160, '#e05a4f'), (210, '#f2c94c'), (770, '#2f8f6b'), (820, '#2f8f6b'), (950, '#e8a93b')]) +
           '<rect x="0" y="1150" width="1080" height="770" fill="#c9a77c"/><rect x="0" y="1150" width="1080" height="12" fill="#b08a5e"/>')
s4.P('s4-sun', 0, .9, dict(ty=430), 'power2.out')
rosa = s4.char('rosa', 300, 1170, .95, propR='eggs', hiddenR=('fuel',))
sam = s4.char('sam', 780, 1170, .95, propL='fuel', hiddenL=('eggs',))
rosa.reach('R', 0, .01, 420, 1010, elbow=-1)
sam.reach('L', 0, .01, 660, 1000, elbow=1)
rosa.look(0, 10)
sam.look(0, -10)
rosa.blink(.5)
# people start trading: both lift their goods to offer them
rosa.reach('R', s4.t(11.7), .45, 450, 860, elbow=-1)
sam.reach('L', s4.t(11.8), .45, 630, 860, elbow=1)
sam.face(s4.t(12.0), 'grin')
rosa.tilt(s4.t(12.2), .3, 6)
# eggs for fuel: hands meet, goods change hands
rosa.reach('R', s4.t(12.95), .35, 515, 800, elbow=-1)
sam.reach('L', s4.t(12.95), .35, 565, 800, elbow=1)
rosa.swap(s4.t(13.32), 'R', 'eggs', 'fuel')
sam.swap(s4.t(13.32), 'L', 'fuel', 'eggs')
rosa.reach('R', s4.t(13.4), .4, 420, 990, elbow=-1)
sam.reach('L', s4.t(13.4), .4, 660, 990, elbow=1)
rosa.face(s4.t(13.45), 'grin')
sam.tilt(s4.t(13.5), .3, -6)
scenes['s4'] = s4

# S5: a haircut for bread
s5 = Scene('s5', 14.15, 15.9)
s5.back = ('<rect width="1080" height="1920" fill="#e7f0f2"/><rect x="0" y="300" width="1080" height="40" fill="#e86a9a" opacity=".5"/>'
           '<rect x="620" y="380" width="360" height="420" rx="20" fill="#cfe3ea" stroke="#9fb8c2" stroke-width="12"/>'
           '<g transform="translate(130 400)"><rect width="40" height="300" rx="20" fill="#fff"/><path d="M0 40 L40 80 M0 120 L40 160 M0 200 L40 240" stroke="#e05a4f" stroke-width="16"/></g>'
           '<rect x="0" y="1150" width="1080" height="770" fill="#c7d3d8"/>'
           + ''.join(f'<rect x="{x}" y="1150" width="90" height="90" fill="#aebcc2"/>' for x in range(0, 1080, 180)))
kim = s5.char('kim', 330, 1170, 1.0, propR='scissors', hiddenR=('bread',))
bruno = s5.char('bruno', 720, 1170, 1.0, propL='bread', hiddenL=())
tufts = ''.join(joint(f's5-tuft{i}', 640 + i * 12, 520 + (i % 2) * 18, body='<path d="M0 0 q6 -14 12 0" fill="none" stroke="#5a3a22" stroke-width="6" stroke-linecap="round"/>',
                      extra=' opacity="0"') for i in range(3))
s5.front = tufts
kim.reach('R', 0, .01, 445, 960, elbow=-1)
bruno.reach('L', 0, .01, 610, 990, elbow=1)
kim.look(0, 10)
bruno.look(0, -12)
bruno.face(0, 'flat')
# snip at Bruno's side hair
kim.reach('R', s5.t(14.25), .3, 625, 560, elbow=1)
for k, t in enumerate((14.6, 14.8, 15.0)):
    s5.P(f'{kim.id}-holdR', s5.t(t), .08, dict(sx=.8), 'power1.in')
    s5.P(f'{kim.id}-holdR', s5.t(t) + .09, .08, dict(sx=1), 'power1.out')
    s5.O(f'#s5-tuft{k}', s5.t(t) + .05, .05, 0, 1)
    s5.P(f's5-tuft{k}', s5.t(t) + .05, .6, dict(ty=900, a=60 * (k - 1)), 'power2.in')
bruno.face(s5.t(14.65), 'o', eyes=1.15)
bruno.tilt(s5.t(14.85), .2, -6)
# bread changes hands
bruno.reach('L', s5.t(15.1), .3, 560, 820, elbow=1)
kim.reach('R', s5.t(15.1), .3, 510, 820, elbow=-1)
kim.swap(s5.t(15.42), 'R', 'scissors', 'bread')
s5.O(f'#{bruno.id}-bread', s5.t(15.42), .06, 1, 0)
bruno.face(s5.t(15.5), 'grin', eyes=1)
bruno.reach('L', s5.t(15.5), .3, 600, 990, elbow=1)
kim.face(s5.t(15.55), 'grin')
scenes['s5'] = s5

# S6: someone writes down who owes what
s6 = Scene('s6', 15.9, 21.0)
s6.back = ('<rect width="1080" height="1920" fill="#f6e7c8"/><rect x="0" y="1150" width="1080" height="770" fill="#d9b98a"/>')
s6.css = '''
    #s6-paper { position: absolute; left: 170px; top: 290px; width: 740px; height: 370px; background: #fffdf6; border-radius: 10px;
      box-shadow: 0 16px 0 #d9c9a0; padding: 30px 46px; color: #2a1d1a; rotate: -2deg; }
    #s6-paper h2 { font-size: 42px; color: #c0392b; margin-bottom: 8px; }
    .s6-line { font-family: "Nunito"; font-weight: 800; font-size: 42px; line-height: 64px; white-space: nowrap; border-bottom: 3px solid #cfe0f2; }
    #s6-stamp { position: absolute; left: 600px; top: 560px; padding: 6px 22px; border: 8px solid #2f8f6b; border-radius: 14px; color: #2f8f6b; font-size: 54px; opacity: 0; rotate: -12deg; }'''
s6.html = '''    <div id="s6-paper"><h2>WHO OWES WHAT</h2>
      <div class="s6-line" id="s6-l1">Sam owes Rosa 6 eggs</div>
      <div class="s6-line" id="s6-l2">Kim owes Bruno 2 loaves</div>
      <div class="s6-line" id="s6-l3">Leo owes Maya 1 favour</div></div>
    <div id="s6-stamp">AGREED ✓</div>'''
crowd = [s6.char(n, x, 1150, .55) for n, x in (('rosa', 210), ('sam', 380), ('bruno', 700), ('kim', 870))]
maya6 = s6.char('maya', 540, 1220, .7, propR='pencil')
s6.front = ('<rect x="200" y="1000" width="680" height="34" rx="10" fill="#9a6a45"/><rect x="230" y="1030" width="620" height="300" fill="#7e5536"/>'
            '<rect x="520" y="972" width="170" height="34" rx="4" fill="#fffdf6" transform="rotate(-4 600 990)"/>')
s6.js_extra = ['''      ["#s6-l1", "#s6-l2", "#s6-l3"].forEach((id, i) => {
        tl.fromTo(id, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: .62, ease: "none", immediateRender: false }, .25 + i * .7);
      });
      tl.fromTo("#s6-stamp", { opacity: 0, scale: 2.2 }, { opacity: 1, scale: 1, duration: .18, ease: "power4.in", immediateRender: false }, 4.0);''']
maya6.reach('R', 0, .01, 600, 990, elbow=1)
maya6.reach('L', 0, .01, 470, 1000, elbow=-1)
maya6.tilt(0, .01, 8)
maya6.look(0, 6)
# scribbling: small strokes along the paper, line by line
t = .25
for line in range(3):
    for k in range(4):
        maya6.reach('R', t, .15, 585 + k * 18, 985 + line * 4, elbow=1, ease='sine.inOut')
        t += .155
    maya6.reach('R', t, .08, 585, 992 + line * 4, elbow=1)
    t = .25 + (line + 1) * .7
for ch in crowd:
    ch.look(0, 0)
for i, ch in enumerate(crowd):
    ch.look(.4 + i * .1, 10 if ch.x < 540 else -10)
    ch.blink(1.3 + i * .37)
# everyone agrees: staggered nods and thumbs up
for i, ch in enumerate(crowd):
    at = s6.t(18.6) + i * .12
    ch.tilt(at, .15, 10)
    ch.tilt(at + .17, .15, -2)
    ch.tilt(at + .34, .15, 8)
    ch.tilt(at + .52, .15, 0)
    side = 'R' if ch.x < 540 else 'L'
    ch.pose(side, at + .1, .3, -150 if side == 'R' else 150, -30 if side == 'R' else 30, 'back.out(2)')
    ch.face(at + .2, 'grin')
maya6.tilt(s6.t(18.8), .3, 0)
maya6.look(s6.t(18.8), 0)
maya6.face(s6.t(19.9), 'grin')
scenes['s6'] = s6

# S7: congratulations, you reinvented money
s7 = Scene('s7', 21.0, 24.5)
s7.back = ('<rect width="1080" height="1920" fill="#2f8f6b"/><circle cx="540" cy="700" r="520" fill="#3aa57c"/>'
           '<rect x="0" y="1150" width="1080" height="770" fill="#24704f"/>')
conf_cols = ['#f2c94c', '#e86a9a', '#7fd6ff', '#fff', '#e8a93b']
conf = ''.join(joint(f's7-c{i}', 120 + (i * 97) % 860, -40 - (i * 53) % 300, a=(i * 37) % 180,
                     body=f'<rect x="-10" y="-5" width="20" height="10" fill="{conf_cols[i % 5]}"/>') for i in range(28))
s7.front = conf
maya7 = s7.char('maya', 540, 1240, 1.15, propR='note', hiddenR=('pencil',))
maya7.reach('R', 0, .01, 700, 1010, elbow=1)
maya7.reach('L', 0, .01, 420, 1010, elbow=-1)
maya7.face(0, 'smile')
for i in range(28):
    s7.P(f's7-c{i}', .1 + (i % 7) * .06, 2.2, dict(ty=1250 + (i * 41) % 300, a=(i * 37) % 180 + 400), 'power1.in')
# lifts the brand new money high
maya7.reach('R', s7.t(21.15), .35, 740, 560, elbow=1, ease='back.out(2)')
maya7.face(s7.t(21.25), 'grin')
s7.raw(s7.t(22.65), f'tl.fromTo("#{maya7.id}-note",{{scale:1}},{{scale:1.6,duration:.25,ease:"back.out(3)",immediateRender:false,transformOrigin:"50% 50%"}},{s7.t(22.65):.3f});')
maya7.reach('L', s7.t(22.7), .35, 380, 700, elbow=-1, ease='back.out(2)')
maya7.blink(s7.t(23.4))
maya7.tilt(s7.t(23.2), .4, -8)
scenes['s7'] = s7

# S8: reflective ending back in the bedroom
s8 = Scene('s8', 24.5, 28.8)
bedroom(s8, clock=False)
maya8 = s8.char('maya', 560, 1490, .9, propR='note')
s8.css = '''
    #s8-card { position: absolute; left: 180px; top: 320px; width: 720px; text-align: center; color: #fffaf0; font-size: 54px; line-height: 1.25; }
    #s8-card .hl { color: #f2c94c; }
    .s8-ch { opacity: 0; }'''
line1, line2 = 'MONEY WAS NEVER THE NUMBERS.', 'IT WAS THE TRUST.'
spans = ''.join(f'<span class="s8-ch">{c}</span>' for c in line1)
spans2 = ''.join(f'<span class="s8-ch hl">{c}</span>' for c in line2)
s8.html = f'    <div id="s8-card">{spans}<br/><br/>{spans2}</div>'
s8.js_extra = ['''      tl.set("#root .s8-ch", { opacity: 0 }, 0);
      tl.to("#root .s8-ch", { opacity: 1, duration: .01, stagger: .045, immediateRender: false }, .3);''']
maya8.rl('R', 0, .01, 90, -330, elbow=1)
maya8.rl('L', 0, .01, -90, -230, elbow=-1)
maya8.tilt(0, .01, 4)
maya8.look(0, 8)
maya8.blink(1.0)
maya8.tilt(1.6, .6, -6)
maya8.look(1.7, 0)
maya8.face(2.35, 'grin')
maya8.blink(3.2)
scenes['s8'] = s8

# ---------------------------------------------------------------- captions
cap_css = '''
    #root { position: absolute; inset: 0; }
    .cap { position: absolute; left: 0; width: 1080px; top: 1120px; text-align: center; font-family: "Archivo Black"; font-size: 58px; line-height: 1.1;
      color: #fff; opacity: 0; white-space: nowrap; -webkit-text-stroke: 12px #1a1420; paint-order: stroke fill; }
    .cap b { color: #ffd43b; font-weight: inherit; }'''
cap_html, cap_js = '', ''
for i, (a, b, txt) in enumerate(CAPS):
    cap_html += f'    <div class="cap" id="cap{i}">{txt}</div>\n'
    cap_js += (f'      tl.fromTo("#cap{i}", {{ opacity: 0, scale: .86 }}, {{ opacity: 1, scale: 1, duration: .12, ease: "back.out(2)", immediateRender: false }}, {a});\n'
               f'      tl.to("#cap{i}", {{ opacity: 0, duration: .08, ease: "power2.in" }}, {b - .08:.3f});\n'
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
sfx = [('declined', 4.66, .55, .55), ('coins', 13.33, .8, .5), ('pop', 3.0, .4, .4), ('whoosh-short', 3.62, .57, .3),
       ('whoosh-short', 5.88, .57, .3), ('whoosh', 10.78, .57, .3), ('whoosh-short', 14.08, .57, .3), ('whoosh-short', 15.84, .57, .3),
       ('whoosh-short', 20.95, .57, .3), ('whoosh', 24.45, .57, .25), ('key-press', .65, .43, .45), ('writing', 16.15, 2.2, .45),
       ('impact-bass-1', 19.9, 2.0, .3), ('ding', 21.2, .55, .4), ('coins2', 22.7, .85, .5), ('typing', 24.8, 1.5, .3)]
for i, t in enumerate((14.67, 14.87, 15.07)):
    sfx.append(('pop', t, .3, .25))
sfx.append(('pop', 9.65, .4, .35))
ext = {'declined': 'wav', 'coins': 'wav', 'coins2': 'wav', 'pop': 'wav', 'ding': 'wav', 'writing': 'wav'}
audio = ''
for i, (s, b) in enumerate(zip(VO, VO_LEN)):
    audio += f'      <audio id="vo{i + 1}" class="clip" src="assets/voice/l{i + 1}.wav" data-start="{s}" data-duration="{b}" data-volume="1.3" data-track-index="4"></audio>\n'
for i, (name, at, dur, vol) in enumerate(sfx):
    audio += f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{name}.{ext.get(name, "mp3")}" data-start="{at}" data-duration="{dur}" data-volume="{vol}" data-track-index="{2 + i % 2}"></audio>\n'
audio += f'      <audio id="music" class="clip" src="assets/music/bgm-sneaky-snitch.mp3" data-start="0" data-duration="{TOTAL}" data-volume="0.16" data-track-index="5"></audio>\n'
hosts = ''.join(f'      <div id="{id}" class="clip" data-composition-id="{id}" data-composition-src="compositions/{id}.html" data-start="{a}" data-duration="{round(b - a, 3)}" '
                f'data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>\n' for id, a, b in SCENES)
index = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #1d2547; }}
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
open('compositions/captions.html', 'w').write(captions)
open('index.html', 'w').write(index)
print('built', len(scenes), 'scenes')

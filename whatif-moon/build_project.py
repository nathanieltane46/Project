"""Builds project.json for the B3 'What if the Moon vanished?' short. Run: python3 build_project.py"""
import json, math

W, G, DIM, RED, DARK = '#e9eaea', '#9aa0a6', '#5c6268', '#e0463c', '#2a2f35'
LEAD, TAIL, VOICE = 0.0, 1.0, 26.96
END = 27.95  # narration 26.957 s + 1 s tail

cues = [(0.00, .52, "Tonight,"), (.54, 2.30, "the Moon vanishes."), (2.32, 3.50, "No explosion."),
        (3.52, 4.52, "No warning."), (4.54, 6.30, "Just a darker sky."), (6.32, 7.19, "By morning,"),
        (7.21, 8.64, "the sea is wrong."), (8.66, 9.88, "The Moon drives"), (9.90, 11.06, "most of our tides."),
        (11.08, 12.31, "Without it, they shrink"), (12.33, 13.88, "to less than half."),
        (13.90, 15.10, "Corals that spawn"), (15.11, 15.93, "by moonlight"), (15.95, 17.41, "lose their signal."),
        (17.43, 19.23, "And over millions of years,"), (19.25, 20.89, "Earth's tilt could wander,"),
        (20.91, 21.93, "dragging the seasons"), (21.95, 22.80, "with it."), (22.82, 23.63, "So tonight,"),
        (23.65, 24.58, "look up."), (24.60, 25.54, "That small light"), (25.56, 27.9, "is holding a lot together.")]
captions = [{"start": a, "end": b, "text": t} for a, b, t in cues]


def path(id, cmds, stroke=W, lw=30, fill='none', **kw):
    return {"id": id, "type": "path", "commands": cmds, "stroke": stroke, "lineWidth": lw, "fill": fill, **kw}

def ell(id, x, y, w, h, fill=W, **kw):
    return {"id": id, "type": "ellipse", "x": x, "y": y, "w": w, "h": h, "fill": fill, **kw}

def rect(id, x, y, w, h, fill=W, radius=0, **kw):
    return {"id": id, "type": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "radius": radius, **kw}

def text(id, x, y, s, size=44, color=W, w=600, **kw):
    return {"id": id, "type": "text", "x": x, "y": y, "text": s, "size": size, "color": color, "w": w, "bold": True, **kw}

def group(id, children, x=0, y=0, **kw):
    return {"id": id, "type": "group", "x": x, "y": y, "children": children, **kw}

def mot(layer, role, reason, keys):
    layer["motion"] = {"role": role, "reason": reason}
    layer["keys"] = keys
    return layer

def person(p, fx, fy, head_keys=None, arm=None):
    """Blank-head pictogram, feet at (fx, fy), about 520 tall. Head pivots at the neck."""
    head = group(p + '-head', [ell(p + '-skull', -54, -112, 108, 108)], pivotX=0, pivotY=0, y=-400)
    parts = [path(p + '-legs', [['M', -34, 0], ['L', -24, -190], ['M', 34, 0], ['L', 24, -190]], lw=40),
             path(p + '-torso', [['M', 0, -200], ['L', 0, -360]], lw=78),
             path(p + '-arm-l', [['M', -44, -350], ['L', -72, -215]], lw=30)]
    parts.append(arm or path(p + '-arm-r', [['M', 44, -350], ['L', 72, -215]], lw=30))
    parts.append(head)
    if head_keys:
        mot(head, 'actor', head_keys[0], head_keys[1])
    return group(p, parts, x=fx, y=fy)

def moon(id, x, y, d, crater_keys=None, **kw):
    s = d / 220
    ck = {"keys": crater_keys} if crater_keys else {}  # craters fade so a squashed Moon never leaves invisible ink
    return group(id, [ell(id + '-disc', 0, 0, d, d, fill=W),
                      ell(id + '-crater-a', 48 * s, 58 * s, 54 * s, 44 * s, fill='#b9bcbf', **ck),
                      ell(id + '-crater-b', 128 * s, 128 * s, 40 * s, 34 * s, fill='#b9bcbf', **ck),
                      ell(id + '-crater-c', 140 * s, 52 * s, 26 * s, 22 * s, fill='#c8cbce', **ck)],
                 x=x, y=y, pivotX=d / 2, pivotY=d / 2, **kw)

def ev(id, cue, kind, layers, start, end, before, after, purpose):
    return {"id": id, "cue_index": cue, "kind": kind, "layer_ids": layers, "start": start, "end": end,
            "before": before, "after": after, "purpose": purpose}

def region(id, role, layers, x, y, w, h, intent):
    return {"id": id, "role": role, "layer_ids": layers, "region": {"x": x, "y": y, "w": w, "h": h}, "intent": intent}

shots = []

# S1 0–2.32 hook: the Moon switches off like an old TV while a person watches.
s = 0.0
m1 = mot(moon('s1-moon', 300, 380, 220, [{"t": .58, "alpha": 1}, {"t": .74, "alpha": 0}], **{"to": 1.12}), 'prop', 'The Moon collapses to a thin line and blinks out, like a TV switching off.',
         [{"t": 0, "scaleY": 1, "scaleX": 1, "alpha": 1}, {"t": .58, "scaleY": 1, "scaleX": 1},
          {"t": .86, "scaleY": .05, "scaleX": 1.25}, {"t": 1.06, "scaleY": .05, "scaleX": .06}])
shots.append({"id": "s1", "start": s, "end": 2.32, "layers": [
    group('s1-room', [rect('s1-window', 140, 240, 700, 760, fill='#151a20', radius=10, stroke=DIM, lineWidth=10),
                      path('s1-bars', [['M', 490, 240], ['L', 490, 1000], ['M', 140, 620], ['L', 840, 620]], stroke=DIM, lw=10),
                      path('s1-floor', [['M', 100, 1640], ['L', 1110, 1640]], stroke=DIM, lw=6)]),
    m1,
    person('s1-p', 900, 1630, ("The watcher's head tips toward the window as the light goes out.",
                               [{"t": 1.2, "angle": 0}, {"t": 1.8, "angle": -0.32}])),
    group('s1-tag', [rect('s1-tag-box', 0, 0, 300, 84, fill=RED, radius=8), text('s1-tag-text', 26, 16, 'WHAT IF?', 52, '#ffffff', 280)], x=780, y=250)],
    "b3_semantics": {"events": [
        ev('s1-off', 1, 'signal_state', ['s1-moon'], .58, 1.2, 'A full bright Moon sits in the night window.',
           'The Moon has collapsed to a line, then a dot, then nothing.', 'Shows the Moon vanishing instantly, the premise of the video.'),
        ev('s1-look', 1, 'action', ['s1-p-head'], 1.2, 1.8, 'The watcher faces forward.',
           'The watcher has turned toward the empty window.', 'A human reaction makes the disappearance feel real.')],
        "graphics": []},
    "portrait": {"intent": "Tall night room: the Moon high in the window, the watcher full-body on the right, hook tag top right.",
                 "background_ids": ['s1-room'],
                 "regions": [region('moon', 'prop', ['s1-moon'], 240, 350, 340, 280, 'The Moon switching off is the hook.'),
                             region('watcher', 'actor', ['s1-p'], 790, 1085, 220, 575, 'The person reacting to the missing Moon.'),
                             region('tag', 'information', ['s1-tag'], 770, 240, 320, 104, 'The WHAT IF label frames the premise.')]}})

# S2 2.32–6.32: no explosion, no warning, just a darker sky.
s = 2.32
boom = [['M', 130, 0], ['L', 160, 85], ['L', 255, 60], ['L', 190, 130], ['L', 260, 200], ['L', 165, 185], ['L', 130, 260],
        ['L', 100, 185], ['L', 5, 200], ['L', 70, 130], ['L', 5, 60], ['L', 100, 85], ['Z']]
warn = [['M', 130, 0], ['L', 260, 230], ['L', 0, 230], ['Z']]
city = group('s2-city', [rect('s2-b1', 0, 160, 160, 340, fill='#3a4048'), rect('s2-b2', 180, 60, 190, 440, fill='#3a4048'),
                         rect('s2-b3', 390, 210, 150, 290, fill='#3a4048'), rect('s2-b4', 560, 110, 200, 390, fill='#3a4048'),
                         rect('s2-b5', 780, 240, 180, 260, fill='#3a4048'),
                         rect('s2-w1', 220, 120, 34, 40, fill='#d9c77a'), rect('s2-w2', 300, 220, 34, 40, fill='#d9c77a'),
                         rect('s2-w3', 610, 180, 34, 40, fill='#d9c77a'), rect('s2-w4', 830, 300, 34, 40, fill='#d9c77a')],
             x=110, y=1000)
glow = rect('s2-glow', 110, 690, 980, 330, fill='#2e3844', radius=10)
shots.append({"id": "s2", "start": s, "end": 6.32, "layers": [
    dict(glow, keys=[{"t": 2.25, "alpha": 1}, {"t": 3.4, "alpha": .3}]),
    mot(group('s2-boom', [path('s2-boom-star', boom, stroke='none', lw=1, fill=W)], x=150, y=280, pivotX=130, pivotY=130),
        'prop', 'The explosion option shrinks as it is ruled out.',
        [{"t": .1, "scaleX": 1, "scaleY": 1}, {"t": .9, "scaleX": .78, "scaleY": .78}]),
    {"id": 's2-boom-x', "type": "line", "x": 110, "y": 250, "points": [[0, 0], [340, 320]], "lineWidth": 16, "color": RED,
     "keys": [{"t": .1, "progress": 0}, {"t": .7, "progress": 1}]},
    mot(group('s2-warn', [path('s2-warn-tri', warn, stroke=W, lw=22, fill='none'),
                          path('s2-warn-mark', [['M', 130, 75], ['L', 130, 150]], stroke=W, lw=22),
                          ell('s2-warn-dot', 118, 178, 24, 24)], x=740, y=290, pivotX=130, pivotY=115),
        'prop', 'The warning sign shrinks as it is ruled out.',
        [{"t": 1.22, "scaleX": 1, "scaleY": 1}, {"t": 1.95, "scaleX": .78, "scaleY": .78}]),
    {"id": 's2-warn-x', "type": "line", "x": 700, "y": 250, "points": [[0, 0], [340, 320]], "lineWidth": 16, "color": RED,
     "keys": [{"t": 1.22, "progress": 0}, {"t": 1.8, "progress": 1}]},
    mot(city, 'prop', 'The skyline and its windows lose their moonlit brightness.',
        [{"t": 2.25, "alpha": 1, "y": 1000}, {"t": 3.4, "alpha": .45, "y": 1012}]),
    person('s2-p', 1010, 1600, ("A person in the street looks up at the darkened sky.",
                                [{"t": 2.3, "angle": 0}, {"t": 3.0, "angle": -0.3}]))],
    "b3_semantics": {"events": [
        ev('s2-noboom', 2, 'state_change', ['s2-boom', 's2-boom-x'], 2.42, 3.22, 'An explosion icon is shown at full size.',
           'The explosion is struck through in red and shrunk.', 'Rules out a dramatic explosion.'),
        ev('s2-nowarn', 3, 'state_change', ['s2-warn', 's2-warn-x'], 3.54, 4.27, 'A warning sign is shown at full size.',
           'The warning sign is struck through and shrunk.', 'Rules out any warning beforehand.'),
        ev('s2-dark', 4, 'state_change', ['s2-glow', 's2-city'], 4.57, 5.72, 'Moonlit sky glows behind a bright skyline.',
           'The sky and skyline have both gone dim.', 'Shows the only visible change is a darker night.'),
        ev('s2-look', 4, 'action', ['s2-p-head'], 4.62, 5.32, 'The person faces forward.', 'The person looks up at the dark sky.',
           'A human notices the missing light.')],
        "graphics": [{"id": 's2-boom-x', "role": "emphasis"}, {"id": 's2-warn-x', "role": "emphasis"}]},
    "portrait": {"intent": "Two ruled-out icons stacked over a dimming skyline, a small person at street level.",
                 "background_ids": [],
                 "regions": [region('boom', 'information', ['s2-boom', 's2-boom-x'], 100, 240, 360, 340, 'Explosion ruled out.'),
                             region('warn', 'information', ['s2-warn', 's2-warn-x'], 690, 240, 360, 340, 'Warning ruled out.'),
                             region('sky', 'prop', ['s2-glow', 's2-city'], 100, 690, 990, 830, 'The sky and city go darker.'),
                             region('walker', 'actor', ['s2-p'], 900, 1055, 220, 575, 'Someone notices the dark sky.')]}})

# S3 6.32–8.66: by morning, the sea is wrong.
s = 6.32
waves = group('s3-water', [rect('s3-sea', 0, 0, 1000, 300, fill='#26323d'),
                           path('s3-wave-a', [['M', 30, 60], ['Q', 130, 20, 230, 60], ['Q', 330, 100, 430, 60], ['Q', 530, 20, 630, 60], ['Q', 730, 100, 830, 60]], stroke=G, lw=8),
                           path('s3-wave-b', [['M', 120, 170], ['Q', 220, 130, 320, 170], ['Q', 420, 210, 520, 170], ['Q', 620, 130, 720, 170], ['Q', 820, 210, 920, 170]], stroke=G, lw=8)],
              x=100, y=820)
shots.append({"id": "s3", "start": s, "end": 8.66, "layers": [
    group('s3-shore', [rect('s3-sand', 100, 1100, 1000, 540, fill='#3b3a36', radius=6)]),
    mot(group('s3-sun', [ell('s3-sun-disc', 0, 0, 170, 170, fill='#e8d9a0')], x=810, y=760), 'prop',
        'The sun rises above the horizon: it is morning.', [{"t": .05, "y": 760}, {"t": .75, "y": 470}]),
    mot(waves, 'prop', 'The waterline pulls back down the beach in the wrong way.',
        [{"t": .9, "y": 820}, {"t": 1.9, "y": 760}]),
    person('s3-p', 330, 1620, ("The beachgoer tilts their head, puzzled at the sea.",
                               [{"t": 1.0, "angle": 0}, {"t": 1.5, "angle": 0.28}, {"t": 2.0, "angle": 0.18}])),
    group('s3-q', [text('s3-q-mark', 0, 0, '?', 150, RED, 120)], x=420, y=900, **{"from": .98})],
    "b3_semantics": {"events": [
        ev('s3-rise', 5, 'state_change', ['s3-sun'], 6.37, 7.07, 'The sun sits low at the horizon.', 'The sun has risen into the sky.',
           'Marks the jump to the next morning.'),
        ev('s3-ebb', 6, 'state_change', ['s3-water'], 7.22, 8.22, 'The sea sits at its usual line.', 'The sea has pulled away from the shore.',
           'Shows the sea behaving wrongly.'),
        ev('s3-puzzle', 6, 'action', ['s3-p-head'], 7.32, 8.32, 'The beachgoer stands upright.', 'The beachgoer has tilted their head, puzzled.',
           'A person reacts to the strange sea.')],
        "graphics": []},
    "portrait": {"intent": "Beach at dawn: rising sun top right, sea band mid-frame, puzzled person full-body bottom left.",
                 "background_ids": ['s3-shore'],
                 "regions": [region('sun', 'prop', ['s3-sun'], 800, 460, 190, 480, 'The sun rising marks morning.'),
                             region('sea', 'prop', ['s3-water'], 100, 750, 1000, 380, 'The sea pulling back.'),
                             region('beachgoer', 'actor', ['s3-p', 's3-q'], 220, 880, 360, 770, 'The puzzled person and the question mark.')]}})

# S4 8.66–13.90: the Moon drives most tides; without it they shrink to under half.
s = 8.66
shots.append({"id": "s4", "start": s, "end": 13.90, "layers": [
    mot(ell('s4-bulge', 160, 490, 440, 260, fill='#2d4a63'), 'prop', 'The ocean bulge pulled toward the Moon flattens once the Moon is gone.',
        [{"t": 2.6, "w": 440, "x": 160}, {"t": 3.6, "w": 330, "x": 215}]),
    group('s4-earth', [ell('s4-earth-disc', 0, 0, 300, 300, fill='#3a4048', stroke=W, lineWidth=6),
                       path('s4-land', [['M', 70, 90], ['Q', 140, 50, 190, 110], ['Q', 150, 170, 90, 150], ['Z']], stroke='none', lw=1, fill='#6f7780')],
          x=230, y=470),
    mot(moon('s4-moon', 880, 545, 150), 'prop', 'The Moon is removed from the picture.',
        [{"t": 2.45, "x": 880, "alpha": 1}, {"t": 3.0, "x": 960, "alpha": 0}]),
    mot({"id": 's4-pull', "type": "arrow", "x": 600, "y": 620, "w": 280, "lineWidth": 8, "color": RED, "to": 2.35,
         "keys": [{"t": .1, "progress": 0}, {"t": 1.2, "progress": 1}]}, 'information', 'The pull arrow draws from the ocean to the Moon.', None),
    text('s4-label-today', 120, 1110, 'TODAY', 46, G, 300),
    mot(rect('s4-bar-today', 120, 1180, 20, 90, fill=W, radius=8), 'information', 'Tide height bar for today grows to full.',
        [{"t": 1.3, "w": 20}, {"t": 2.2, "w": 900}]),
    text('s4-label-none', 120, 1330, 'NO MOON', 46, G, 300),
    mot(rect('s4-bar-none', 120, 1400, 20, 90, fill=RED, radius=8), 'information', 'Tide height without the Moon grows only to about 45 percent.',
        [{"t": 3.7, "w": 20}, {"t": 4.5, "w": 400}]),
    {"id": 's4-half', "type": "line", "x": 570, "y": 1160, "points": [[0, 0], [0, 350]], "lineWidth": 5, "color": G}],
    "b3_semantics": {"events": [
        ev('s4-pull-ev', 7, 'relationship', ['s4-pull'], 8.76, 9.88, 'Earth, its ocean bulge and the Moon sit apart.',
           'An arrow runs from the ocean bulge to the Moon.', 'Shows the Moon pulling the ocean, which makes tides.'),
        ev('s4-today', 8, 'state_change', ['s4-bar-today'], 9.96, 10.86, 'The TODAY tide bar is empty.', 'The TODAY bar is full width.',
           'Sets the baseline: tides as they are now.'),
        ev('s4-remove', 9, 'action', ['s4-moon'], 11.11, 11.66, 'The Moon sits to the right of Earth.', 'The Moon has slid away and vanished.',
           'Removes the Moon from the tide system.'),
        ev('s4-flatten', 9, 'state_change', ['s4-bulge'], 11.26, 12.26, 'The ocean bulge is stretched toward the Moon.',
           'The bulge has shrunk close to Earth.', 'Shows tides weakening without the Moon.'),
        ev('s4-less', 10, 'state_change', ['s4-bar-none'], 12.36, 13.16, 'The NO MOON tide bar is empty.',
           'The NO MOON bar stops before the halfway line.', 'Quantifies the tides as less than half.')],
        "graphics": [{"id": 's4-pull', "role": "connector", "event_id": 's4-pull-ev', "relation": "The Moon's gravity draws the ocean bulge toward it.",
                      "directed": True, "source": {"layer_id": 's4-bulge', "x": 440, "y": 130}, "target": {"layer_id": 's4-moon', "x": 0, "y": 75}},
                     {"id": 's4-half', "role": "emphasis"}]},
    "portrait": {"intent": "Earth and Moon diagram in the top half, a two-bar tide meter in the bottom half.",
                 "background_ids": [],
                 "regions": [region('system', 'prop', ['s4-bulge', 's4-earth', 's4-moon', 's4-pull'], 150, 460, 970, 320, 'Moon pulling the ocean, then removed.'),
                             region('meter', 'information', ['s4-label-today', 's4-bar-today', 's4-label-none', 's4-bar-none', 's4-half'],
                                    110, 1100, 940, 420, 'Tide height today against without the Moon.')]}})
# The arrow needs no keys on its motion helper call; set them explicitly.
shots[-1]["layers"][3]["keys"] = [{"t": .1, "progress": 0}, {"t": 1.2, "progress": 1}]

# S5 13.90–17.43: corals that spawn by moonlight lose their signal.
s = 13.90
coral = group('s5-coral', [path('s5-coral-a', [['M', 200, 420], ['L', 200, 10], ['M', 200, 220], ['L', 90, 90], ['M', 200, 160], ['L', 320, 40],
                                                 ['M', 90, 90], ['L', 60, 20], ['M', 320, 40], ['L', 370, 0]], stroke='#d9a08f', lw=26),
                           path('s5-coral-b', [['M', 560, 420], ['L', 560, 140], ['M', 560, 260], ['L', 470, 170], ['M', 560, 220], ['L', 660, 120]],
                                stroke='#b97f70', lw=24)],
              x=300, y=1100)
dots = group('s5-spawn', [ell('s5-d1', 170, 0, 22, 22, fill='#f2e6c8'), ell('s5-d2', 230, -40, 18, 18, fill='#f2e6c8'),
                          ell('s5-d3', 120, -70, 16, 16, fill='#f2e6c8'), ell('s5-d4', 540, -20, 20, 20, fill='#f2e6c8'),
                          ell('s5-d5', 600, -60, 16, 16, fill='#f2e6c8')], x=300, y=1060)
shots.append({"id": "s5", "start": s, "end": 17.43, "layers": [
    group('s5-seabed', [rect('s5-water', 100, 200, 1000, 1440, fill='#16212b', radius=10),
                        path('s5-floor', [['M', 100, 1540], ['Q', 400, 1490, 700, 1540], ['Q', 900, 1570, 1100, 1530]], stroke='#3b3a36', lw=30)]),
    mot(moon('s5-moon', 820, 260, 150, [{"t": 2.1, "alpha": 1}, {"t": 2.25, "alpha": 0}]), 'prop', 'The Moon blinks out, so the coral loses its moonlight cue.',
        [{"t": 2.1, "scaleY": 1, "alpha": 1}, {"t": 2.35, "scaleY": .05, "alpha": 1}, {"t": 2.5, "scaleY": .05, "alpha": 0}]),
    mot({"id": 's5-beam', "type": "line", "x": 895, "y": 410, "points": [[0, 0], [-395, 700]], "lineWidth": 10, "color": '#e8d9a0', "to": 2.05},
        'information', 'A beam of moonlight reaches down to the coral.', [{"t": .05, "progress": 0}, {"t": 1.1, "progress": 1}]),
    coral,
    mot(dots, 'prop', 'Coral spawn rises on the moonlit cue, then sinks when the cue is gone.',
        [{"t": 1.2, "y": 1060, "alpha": 0}, {"t": 1.3, "alpha": 1}, {"t": 1.85, "y": 880}, {"t": 2.5, "y": 880, "alpha": 1},
         {"t": 3.2, "y": 1040, "alpha": .25}])],
    "b3_semantics": {"events": [
        ev('s5-light', 11, 'relationship', ['s5-beam'], 13.95, 15.0, 'The Moon and coral sit apart in dark water.',
           'A beam of moonlight joins the Moon to the coral.', 'Shows moonlight acting as the coral spawning cue.'),
        ev('s5-spawn-up', 12, 'action', ['s5-spawn'], 15.1, 15.75, 'No spawn in the water.', 'Spawn dots have risen above the coral.',
           'Shows the coral spawning on the moonlight cue.'),
        ev('s5-blink', 13, 'signal_state', ['s5-moon'], 16.0, 16.4, 'The Moon is lit above the reef.', 'The Moon has blinked out.',
           'The cue disappears.'),
        ev('s5-stop', 13, 'action', ['s5-spawn'], 16.4, 17.1, 'Spawn dots float high.', 'The dots sink back and fade.',
           'Shows spawning failing without the signal.')],
        "graphics": [{"id": 's5-beam', "role": "connector", "event_id": 's5-light', "relation": 'Moonlight travels from the Moon to the coral as its spawning signal.',
                      "directed": True, "source": {"layer_id": 's5-moon', "x": 75, "y": 150}, "target": {"layer_id": 's5-coral', "x": 200, "y": 10}}]},
    "portrait": {"intent": "Tall underwater frame: Moon top right, beam diagonal down to coral at the bottom.",
                 "background_ids": ['s5-seabed'],
                 "regions": [region('moon', 'prop', ['s5-moon', 's5-beam'], 480, 250, 610, 880, 'Moon and its light beam.'),
                             region('reef', 'actor', ['s5-coral', 's5-spawn'], 330, 790, 720, 750, 'Coral and its spawn.')]}})

# S6 17.43–22.82: over millions of years the tilt wanders, dragging seasons.
s = 17.43
axis = group('s6-axis', [path('s6-axis-line', [['M', 0, -320], ['L', 0, 320]], stroke=RED, lw=10),
                         group('s6-tag-sum', [rect('s6-tag-sum-box', -110, -400, 220, 64, fill='#e8d9a0', radius=8),
                                              text('s6-tag-sum-text', -92, -390, 'SUMMER', 40, '#1a1d21', 200)]),
                         group('s6-tag-win', [rect('s6-tag-win-box', -110, 340, 220, 64, fill='#9fc3e0', radius=8),
                                              text('s6-tag-win-text', -86, 350, 'WINTER', 40, '#1a1d21', 200)])],
             x=600, y=1000)
shots.append({"id": "s6", "start": s, "end": 22.82, "layers": [
    text('s6-years-label', 140, 250, 'MILLIONS OF YEARS', 44, G, 700),
    rect('s6-time-track', 140, 320, 920, 24, fill=DARK, radius=12),
    mot(rect('s6-time-bar', 140, 320, 24, 24, fill=W, radius=12), 'information', 'A timeline bar sweeps across millions of years.',
        [{"t": .1, "w": 24}, {"t": 1.4, "w": 920}]),
    group('s6-earth', [ell('s6-earth-disc', 0, 0, 400, 400, fill='#3a4048', stroke=W, lineWidth=6),
                       path('s6-land', [['M', 90, 120], ['Q', 200, 60, 280, 150], ['Q', 220, 240, 120, 210], ['Z']], stroke='none', lw=1, fill='#6f7780')],
          x=400, y=800),
    mot(axis, 'prop', "Earth's tilt axis wanders, carrying the season tags with it.",
        [{"t": 1.85, "angle": .41}, {"t": 2.5, "angle": .95}, {"t": 3.1, "angle": .2},
         {"t": 3.5, "angle": .2}, {"t": 4.5, "angle": -.55}]),
    text('s6-tilt-now', 140, 1520, 'TILT TODAY: 23.4°', 40, G, 600)],
    "b3_semantics": {"events": [
        ev('s6-time', 14, 'state_change', ['s6-time-bar'], 17.53, 18.83, 'The timeline bar is empty.', 'The timeline bar spans millions of years.',
           'Shows a huge stretch of time passing.'),
        ev('s6-wander', 15, 'action', ['s6-axis'], 19.28, 20.53, "Earth's axis leans at about 23 degrees.", 'The axis has swung far over and back.',
           'Shows the tilt drifting without the Moon to steady it.'),
        ev('s6-drag', 16, 'action', ['s6-axis', 's6-tag-sum', 's6-tag-win'], 20.93, 21.93, 'The season tags sit near their usual places.',
           'The axis has swung the other way, dragging both season tags with it.', 'Shows the seasons moving with the tilt.')],
        "graphics": [{"id": 's6-axis-line', "role": "artwork"}]},
    "portrait": {"intent": "Timeline across the top, large Earth with a swinging tilt axis and season tags centred below.",
                 "background_ids": [],
                 "regions": [region('time', 'information', ['s6-years-label', 's6-time-track', 's6-time-bar'], 130, 240, 940, 120, 'Millions of years passing.'),
                             region('globe', 'prop', ['s6-earth', 's6-axis'], 200, 520, 800, 960, 'Earth and its wandering tilt with seasons.'),
                             region('note', 'information', ['s6-tilt-now'], 130, 1510, 600, 60, 'Today\'s tilt for reference.')]}})

# S7 22.82–end: the Moon returns; look up; it holds a lot together.
s = 22.82
arm7 = mot(group('s7-p-arm', [path('s7-p-arm-r', [['M', 0, 0], ['L', 28, 135]], lw=30)], x=44, y=-350, pivotX=0, pivotY=0),
           'actor', 'The person raises an arm to point up at the Moon.', [{"t": .85, "angle": 0}, {"t": 1.3, "angle": 2.75}])
icons = [('s7-tide', 140, [path('s7-tide-w', [['M', 0, 60], ['Q', 40, 20, 80, 60], ['Q', 120, 100, 160, 60]], stroke='#9fc3e0', lw=16)]),
         ('s7-coral', 470, [path('s7-coral-w', [['M', 80, 130], ['L', 80, 20], ['M', 80, 70], ['L', 30, 30], ['M', 80, 60], ['L', 130, 20]], stroke='#d9a08f', lw=16)]),
         ('s7-globe', 800, [ell('s7-globe-w', 20, 0, 130, 130, fill='#3a4048', stroke=W, lineWidth=6),
                            path('s7-globe-axis', [['M', 60, -10], ['L', 110, 140]], stroke=RED, lw=6)])]
layers7 = [group('s7-sky', [ell('s7-star1', 160, 260, 10, 10, fill=G), ell('s7-star2', 980, 330, 8, 8, fill=G),
                            ell('s7-star3', 260, 620, 8, 8, fill=G), ell('s7-star4', 1060, 700, 10, 10, fill=G),
                            path('s7-ground', [['M', 100, 1640], ['L', 1110, 1640]], stroke=DIM, lw=6)]),
           mot(moon('s7-moon', 530, 250, 220, [{"t": .4, "alpha": 0}, {"t": .6, "alpha": 1}]), 'prop', 'The Moon switches back on.',
               [{"t": .05, "scaleY": .05, "alpha": 0}, {"t": .15, "alpha": 1}, {"t": .6, "scaleY": 1}]),
           {"id": 's7-ring', "type": "ellipse", "x": 500, "y": 220, "w": 280, "h": 280, "fill": 'none', "stroke": RED, "lineWidth": 8,
            "from": 1.78, "pivotX": 140, "pivotY": 140, "keys": [{"t": 1.8, "scaleX": 1.2, "scaleY": 1.2, "alpha": 0}, {"t": 2.3, "scaleX": 1, "scaleY": 1, "alpha": 1}]}]
graphics7 = [{"id": 's7-ring', "role": "emphasis"}]
for i, (iid, x, kids) in enumerate(icons):
    layers7.append(group(iid, [rect(iid + '-box', 0, 0, 170, 170, fill='#1c2229', radius=14, stroke=DIM, lineWidth=4),
                               group(iid + '-art', kids, x=5, y=20)], x=x, y=800))
    tx, ty = x + 85, 800
    sx, sy = 640, 470
    layers7.append(mot({"id": iid + '-link', "type": "line", "x": sx, "y": sy, "points": [[0, 0], [tx - sx, ty - sy]], "lineWidth": 6, "color": '#e8d9a0'},
                       'information', 'A line ties the Moon to something it holds steady.',
                       [{"t": 2.8 + i * .2, "progress": 0}, {"t": 3.4 + i * .2, "progress": 1}]))
    graphics7.append({"id": iid + '-link', "role": "connector", "event_id": 's7-links', "relation": 'The Moon steadies this part of Earth.',
                      "directed": False, "source": {"layer_id": 's7-moon', "x": 110, "y": 220}, "target": {"layer_id": iid, "x": 85, "y": 0}})
layers7.append(person('s7-p', 900, 1630, ("The person tips their head up toward the Moon.", [{"t": .85, "angle": 0}, {"t": 1.3, "angle": -0.3}]), arm=arm7))
shots.append({"id": "s7", "start": s, "end": END, "layers": layers7,
    "b3_semantics": {"events": [
        ev('s7-back', 18, 'signal_state', ['s7-moon'], 22.87, 23.42, 'The sky is empty.', 'The Moon is back, full and bright.',
           'Returns to reality for the call to action.'),
        ev('s7-point', 19, 'action', ['s7-p-arm', 's7-p-head'], 23.67, 24.12, 'The person stands with arms down.',
           'The person points and looks up at the Moon.', 'Acts out the instruction: look up.'),
        ev('s7-links', 21, 'relationship', ['s7-tide-link', 's7-coral-link', 's7-globe-link'], 25.62, 26.82,
           'The Moon and the three icons sit apart.', 'Lines join the Moon to tides, coral and the tilted globe.',
           'Ties the Moon to everything the video showed it holding together.')],
        "graphics": graphics7},
    "portrait": {"intent": "Moon high centre, three icons in a row mid-frame tied to it, the person pointing up bottom right.",
                 "background_ids": ['s7-sky'],
                 "regions": [region('moon', 'prop', ['s7-moon', 's7-ring'], 440, 185, 400, 380, 'The Moon returns and is singled out.'),
                             region('links', 'information', ['s7-tide', 's7-coral', 's7-globe', 's7-tide-link', 's7-coral-link', 's7-globe-link'],
                                    130, 460, 860, 530, 'What the Moon holds together.'),
                             region('pointer', 'actor', ['s7-p'], 780, 1060, 300, 610, 'Person looking and pointing up.')]}})

project = {
    "version": 1, "style": "B3", "width": 720, "height": 1280, "fps": 30,
    "voice": {"path": "audio/narration.wav", "lead": LEAD, "tail": TAIL},
    "reference_review": {"author_id": "claude-whatif-moon",
                         "capability": {"mode": "sample_target", "environment": "Cloud container, local canvas renderer, ffmpeg; frames inspected as still images, no live audio playback.",
                                        "limitations": []}},
    "television": {"enabled": True, "intensity": 0.45},
    "captions": captions, "shots": shots,
    "music": {"path": "audio/music/bgm-investigations.mp3", "gain": 0.07},
    "ambience": [{"path": "audio/sfx/amb_outdoor1_loop.ogg", "start": 0, "end": 6.32, "gain": 0.05},
                 {"path": "audio/sfx/loop_water_01.ogg", "start": 6.32, "end": 17.43, "gain": 0.06},
                 {"path": "audio/sfx/amb_outdoor1_loop.ogg", "start": 17.43, "end": 27.956, "gain": 0.05}],
    "sfx": [{"kind": "file", "path": "audio/sfx/glitch_001.ogg", "time": 0.62, "gain": 0.5},
            {"kind": "file", "path": "audio/sfx/minimize_001.ogg", "time": 2.45, "gain": 0.35},
            {"kind": "file", "path": "audio/sfx/minimize_001.ogg", "time": 3.56, "gain": 0.35},
            {"kind": "file", "path": "audio/sfx/bubble_01.ogg", "time": 15.12, "gain": 0.4},
            {"kind": "file", "path": "audio/sfx/glitch_002.ogg", "time": 16.0, "gain": 0.45},
            {"kind": "file", "path": "audio/sfx/maximize_001.ogg", "time": 22.88, "gain": 0.35}],
}
json.dump(project, open('project.json', 'w'), indent=1, ensure_ascii=False)
print('ok', END, len(shots), 'shots', len(captions), 'cues')

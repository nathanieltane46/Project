"""Generates index.html + compositions for 'Why Did the Lights Go Out?' (45 s vertical loop).
All picture is real-time 3D (compositions/world.html, Three.js) with a DOF/grain/vignette pass; captions are HTML.
Everything that moves is periodic over 45 s so the last frame matches the first. Re-run: python3 build.py"""
import json, os

W, H, TOTAL = 1080, 1920, 45.0
SHOTS = [(0, 4), (4, 9), (9, 15), (15, 21), (21, 27), (27, 34), (34, 40), (40, 45)]
VO = [0.3, 4.5, 9.6, 15.5, 21.5, 27.6, 34.6, 40.6]
LINES = ["Why did every light go out?", "Only one house is still lit.", "The moon's lantern was taken.", "Who has the moon's lantern?",
         "The badger took it. But why?", "Can it be fixed before dawn?", "The cub is still coughing.", "What was the moon before it was a lantern?"]
# caption on screen from its line's start to just before the shot ends; frame 0 and the last frame carry none (loop match)
CAPS = [(VO[i], SHOTS[i][1] - .3, LINES[i]) for i in range(8)]
assert CAPS[-1][1] < TOTAL - .2 and CAPS[0][0] > 0

WORLD_JS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'world.js')).read()
world = f'''<template>
  <style> #root {{ position: absolute; inset: 0; background: #050a14; }} #gl {{ position: absolute; inset: 0; width: {W}px; height: {H}px; }} </style>
  <div id="root" data-composition-id="world" data-width="{W}" data-height="{H}"><canvas id="gl" width="{W}" height="{H}"></canvas></div>
  <script>{WORLD_JS.replace('%TOTAL%', str(TOTAL))}</script>
</template>
'''

cap_html, cap_js = '', ''
for i, (a, b, txt) in enumerate(CAPS):
    cap_html += f'    <div class="cap" id="cap{i}">{txt}</div>\n'
    cap_js += (f'      tl.fromTo("#cap{i}", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: .45, ease: "power2.out", immediateRender: false }}, {a});\n'
               f'      tl.to("#cap{i}", {{ opacity: 0, duration: .3, ease: "power1.in" }}, {b - .3:.2f});\n'
               f'      tl.set("#cap{i}", {{ visibility: "hidden" }}, {b:.2f});\n')
captions = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    /* middle third only: clear of the top 250 px and bottom 350 px */
    .cap {{ position: absolute; left: 190px; width: 700px; top: 1060px; text-align: center; font-family: "Playfair Display"; font-weight: 700;
      font-size: 62px; line-height: 1.18; color: #fff; opacity: 0;
      text-shadow: 0 2px 6px rgba(0,0,0,.55), 0 4px 26px rgba(0,0,0,.6); }}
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

index = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script src="assets/lib/three.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #050a14; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
      <div id="world" class="clip" data-composition-id="world" data-composition-src="compositions/world.html" data-start="0" data-duration="{TOTAL}" data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>
      <div id="caps" class="clip" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-track-kind="captions" data-width="{W}" data-height="{H}"></div>
      <audio id="mix" class="clip" src="assets/audio/soundtrack.wav" data-start="0" data-duration="{TOTAL}" data-volume="1" data-track-index="2"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''


def srt_time(t):
    return f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)):03d}'


os.makedirs('compositions', exist_ok=True)
open('compositions/world.html', 'w').write(world)
open('compositions/captions.html', 'w').write(captions)
open('index.html', 'w').write(index)
open('captions.srt', 'w').write(''.join(f'{i + 1}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n' for i, (a, b, t) in enumerate(CAPS)))
VO_LEN = [2.01, 2.52, 2.58, 2.24, 2.26, 2.24, 2.09, 2.84]  # measured l1-l8.wav
COUGHS = [30.7, 32.1, 33.4, 35.2, 37.9, 39.2]  # keep in step with world.js
json.dump({'vo': VO, 'vo_len': VO_LEN, 'coughs': COUGHS, 'lines': LINES, 'total': TOTAL}, open('timing.json', 'w'), indent=1)
print('built')

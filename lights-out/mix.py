# Builds assets/audio/soundtrack.wav: synth music bed (-24 LUFS, ducked under speech), SFX, narration (-14 LUFS).
# Everything periodic uses whole cycles over 45 s and noise is circular, so the audio loops seamlessly too.
import json, re, subprocess
import numpy as np

SR, T = 48000, 45.0
N = int(SR * T)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
tm = json.load(open("timing.json"))
VO = tm["vo"]

def ff_read(path):  # any audio file -> mono float32 at SR
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

def lufs(x):  # integrated loudness via ffmpeg ebur128 (stereo = mono duplicated)
    p = "/tmp/claude-0/s/698012930873/scratchpad/_m.wav"; write(p, x)
    err = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])

def write(path, x, codec="pcm_f32le", af=None):
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ac", "2", "-ar", str(SR), "-i", "-"] + (["-af", af] if af else []) + ["-c:a", codec, path],
                   input=np.ascontiguousarray(st).tobytes(), check=True)

def norm_to(x, target):
    return x * 10 ** ((target - lufs(x)) / 20)

def circ_filter(x, lo, hi):  # circular FFT band-pass: no edge, loops cleanly
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))

def place(buf, clip, at):  # add clip at time `at`, wrapping around the loop
    i = int(at * SR) % N
    for k in range(0, len(clip), N):
        part = clip[k:k + N]; j = np.arange(len(part)) + i; buf[j % N] += part

def P(n): return 2 * np.pi * n / T  # n whole cycles per loop
def snap(hz): return round(hz * T) / T  # frequency with whole cycles per loop

# ---------- music: a slow Dm9 pad, breathing, with sparse bell notes
pad = np.zeros(N)
for hz, a in [(73.42, .5), (110.0, .4), (174.61, .3), (261.63, .22), (329.63, .16), (440.0, .08)]:
    for det in (-.6, 0, .6):  # a light chorus
        f = snap(hz + det); pad += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * (.7 + .3 * np.sin(P(rng.integers(1, 4)) * t + rng.uniform(0, 6.28)))
pad *= .75 + .25 * np.sin(P(3) * t)
bells = np.zeros(N)
for at, hz in [(1.2, 587.33), (6.5, 440.0), (12.0, 523.25), (18.4, 659.26), (24.0, 587.33), (29.5, 440.0), (35.0, 523.25), (41.0, 880.0), (43.2, 659.26)]:
    d = np.arange(int(SR * 3.5)) / SR
    place(bells, (np.sin(2 * np.pi * hz * d) + .3 * np.sin(2 * np.pi * hz * 2.76 * d)) * np.exp(-d * 1.6) * np.minimum(1, d / .01), at)
wind = circ_filter(rng.standard_normal(N), 150, 900) * (.6 + .4 * np.sin(P(2) * t + 1))
music = norm_to(pad + .35 * bells + .5 * wind / np.abs(wind).max() * np.abs(pad).max(), -24)

# ---------- sfx
fx = np.zeros(N)
def burst(dur, lo, hi, attack=.005, decay=20):
    d = np.arange(int(SR * dur)) / SR; n = rng.standard_normal(len(d))
    X = np.fft.rfft(n); f = np.fft.rfftfreq(len(n), 1 / SR); X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(n)) * np.minimum(1, d / attack) * np.exp(-d * decay)
for k in range(int((12.6 - 9.2) * 2.67)):  # snow crunches under the fox's paws
    place(fx, .6 * burst(.12, 600, 5000, decay=30), 9.2 + k / 2.67)
for at in (11.4, 11.85):  # owl hoot, two notes
    d = np.arange(int(SR * .45)) / SR
    place(fx, .5 * np.sin(2 * np.pi * (380 + 8 * np.sin(2 * np.pi * 6 * d)) * d) * np.sin(np.pi * d / .45) ** 2, at)
for c in tm["coughs"]:  # the cub's cough: two short throaty bursts
    place(fx, .9 * burst(.18, 250, 2200, .01, 14), c); place(fx, .6 * burst(.14, 250, 2200, .01, 16), c + .2)
for k in range(46):  # spark crackle while the lantern is mended
    place(fx, rng.uniform(.3, 1) * burst(.03, 2000, 12000, .001, 120), 35.6 + rng.uniform(0, 1.6))
for at in (4.0, 40.0):  # crane whooshes
    d = np.arange(int(SR * 1.6)) / SR
    w = burst(1.6, 200, 2500, .6, 0) * np.sin(np.pi * d / 1.6) ** 2; place(fx, .5 * w, at - .4)
fx = norm_to(fx, -27)

# ---------- narration
voice = np.zeros(N)
for i, at in enumerate(VO): place(voice, ff_read(f"assets/voice/l{i + 1}.wav"), at)
voice = norm_to(voice, -14)

# ---------- duck the music ~7 dB under speech (smoothed, circular)
act = np.zeros(N)
for i, at in enumerate(VO): a = int(at * SR); act[np.arange(a, a + int(tm["vo_len"][i] * SR)) % N] = 1
win = int(.25 * SR); k = np.hanning(2 * win); k /= k.sum()
env = np.fft.irfft(np.fft.rfft(act) * np.fft.rfft(np.roll(np.pad(k, (0, N - len(k))), -win)), N).clip(0, 1)
ducked = music * 10 ** (-7 * env / 20)

mix = voice + ducked + fx
# a brick-wall limiter at -1 dBFS catches speech peaks without lowering the whole mix
def limit(x, ceil=.89, look=240):  # look-ahead peak limiter: gain is the window minimum, smoothed, never above what a sample needs
    g = np.minimum(1, ceil / (np.abs(x) + 1e-12))
    g = np.lib.stride_tricks.sliding_window_view(np.concatenate([g[-look:], g, g[:look]]), 2 * look + 1).min(axis=1)
    k = np.hanning(look); k /= k.sum(); gs = np.convolve(np.concatenate([g[-look:], g, g[:look]]), k, "same")[look:-look]
    return x * np.minimum(gs, g)
for _ in range(3):  # bring the whole mix to -14 LUFS; the limiter shaves a little, so correct and re-measure
    mix = mix * 10 ** ((-14 - lufs(limit(mix))) / 20)
mix = limit(mix)
write("assets/audio/soundtrack.wav", mix, "pcm_s16le")
write("assets/audio/stem-voice.wav", limit(voice), "pcm_s16le"); write("assets/audio/stem-music.wav", music, "pcm_s16le")
final = mix
print(json.dumps({"voice_lufs": lufs(voice), "music_lufs": lufs(music), "ducked_music_lufs": lufs(ducked), "fx_lufs": lufs(fx),
                  "mix_lufs": lufs(final), "mix_peak_db": round(20 * np.log10(np.abs(final).max()), 2), "pre_limit_peak_db": round(20 * np.log10(np.abs(mix).max()), 2)}))
